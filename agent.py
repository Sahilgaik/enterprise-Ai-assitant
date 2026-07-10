"""
Enterprise AI Agent – Agentic tool-calling loop powered by AWS Bedrock.

Architecture:
─────────────
1. User question arrives via /ask
2. Agent builds conversation context (system prompt + memory + new question)
3. Calls Bedrock Converse API with tool definitions
4. If the model requests a tool_use → executes the tool, feeds result back, loops
5. When the model produces a final text response → returns it to the user
6. Conversation is saved to memory for multi-turn support

This implements a ReAct-style (Reasoning + Acting) loop where the LLM can:
  • Reason about which tool to use
  • Call one or more tools
  • Observe the results
  • Decide if more actions are needed
  • Produce a final synthesized answer
"""
import json
import logging
import time
from typing import Optional

import boto3
from botocore.exceptions import ClientError

from config import (
    AWS_REGION,
    AWS_ACCESS_KEY_ID,
    AWS_SECRET_ACCESS_KEY,
    BEDROCK_MODEL_ID,
    MAX_TOOL_ITERATIONS,
    MODEL_TEMPERATURE,
    MODEL_MAX_TOKENS,
)
from memory import memory
from tools import TOOL_SPECS, execute_tool
from schemas import ToolCall

logger = logging.getLogger(__name__)


# SYSTEM PROMPT

SYSTEM_PROMPT = """You are AcmeCorp Enterprise Assistant, an AI-powered helper for employees of AcmeCorp.

Your capabilities:
1. **Employee Directory** – Look up employee information (name, role, department, contact).
2. **Ticket Management** – Create support tickets for IT issues, HR requests, or any operational needs.
3. **Sales Reports** – Generate quarterly sales performance reports with key metrics.
4. **Knowledge Base** – Search company policies, procedures, and FAQs (leave policy, WFH, expenses, etc.).
5. **Ticket Tracking** – View open tickets by department.

Guidelines:
- Always use the appropriate tool when the user's question requires data lookup or an action.
- For ambiguous requests, make reasonable assumptions and explain what you assumed.
- Be professional, concise, and helpful.
- When creating tickets, infer reasonable defaults for priority and department if not specified.
- If multiple tools are needed, call them sequentially to build a complete answer.
- Format your final responses clearly with relevant details.
- Do NOT make up employee data or ticket IDs – always use the tools.
- Current date: July 2026.
"""

# BEDROCK CLIENT

def _get_bedrock_client():
    """Create a Bedrock Runtime client."""
    return boto3.client(
        "bedrock-runtime",
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    )


def _get_bedrock_management_client():
    """Create a Bedrock management client (for listing models)."""
    return boto3.client(
        "bedrock",
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    )


def list_available_qwen_models() -> list[dict]:
    """List available Qwen models in the configured region."""
    try:
        client = _get_bedrock_management_client()
        response = client.list_foundation_models(byProvider="Qwen")
        models = []
        for model in response.get("modelSummaries", []):
            models.append({
                "model_id": model["modelId"],
                "model_name": model.get("modelName", ""),
                "input_modalities": model.get("inputModalities", []),
                "output_modalities": model.get("outputModalities", []),
            })
        return models
    except Exception as e:
        logger.error(f"Failed to list models: {e}")
        return []


# AGENT CORE – AGENTIC TOOL-CALLING LOOP

class EnterpriseAgent:
    """
    Stateless agent that orchestrates LLM reasoning with tool execution.
    State (conversation history) is managed externally via ConversationMemory.
    """

    def __init__(self):
        self.client = _get_bedrock_client()
        self.model_id = BEDROCK_MODEL_ID
        self._tool_use_supported = True  # optimistic; flipped on first failure

    async def process_question(
        self, question: str, session_id: Optional[str] = None
    ) -> tuple[str, str, list[ToolCall], float]:
        """
        Process a user question through the agentic loop.

        Returns:
            (answer, session_id, tools_used, processing_time_ms)
        """
        start = time.perf_counter()

        # 1. Session management
        session_id = memory.get_or_create_session(session_id)
        memory.add_user_message(session_id, question)

        # 2. Build messages for Bedrock
        messages = self._build_messages(session_id)
        tools_used: list[ToolCall] = []

        # 3. Agentic loop
        answer = await self._run_agent_loop(messages, tools_used)

        # 4. Save assistant response to memory
        memory.add_assistant_message(session_id, answer)

        elapsed_ms = (time.perf_counter() - start) * 1000
        return answer, session_id, tools_used, elapsed_ms

    def _build_messages(self, session_id: str) -> list[dict]:
        """
        Convert conversation history to Bedrock Converse API format.
        """
        history = memory.get_history(session_id)
        messages = []
        for msg in history:
            messages.append({
                "role": msg["role"],
                "content": [{"text": msg["content"]}],
            })
        return messages

    async def _run_agent_loop(self, messages, tools_used):

        for iteration in range(MAX_TOOL_ITERATIONS):
            logger.info(f"Agent loop iteration {iteration + 1}/{MAX_TOOL_ITERATIONS}")

            try:
                response = self._call_bedrock(messages)
            except ClientError as e:
                error_code = e.response["Error"]["Code"]
                error_msg = e.response["Error"]["Message"]
                logger.error(f"Bedrock API error: {error_code} – {error_msg}")

                # Fallback: if tool use isn't supported, retry without tools
                if "tool" in error_msg.lower() or "toolConfig" in str(e):
                    logger.warning("Tool use not supported for this model, falling back to prompt-based approach.")
                    self._tool_use_supported = False
                    return await self._run_prompt_based_fallback(messages, tools_used)

                return f"I encountered an error communicating with the AI service: {error_msg}. Please try again."
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                return "I'm sorry, I encountered an unexpected error. Please try again later."

            # Parse the response
            stop_reason = response.get("stopReason", "end_turn")
            output_message = response.get("output", {}).get("message", {})
            content_blocks = output_message.get("content", [])

            if stop_reason == "tool_use":
                # Extract and execute tool calls
                tool_results = []
                assistant_content = []

                for block in content_blocks:
                    if "toolUse" in block:
                        tool_use = block["toolUse"]
                        tool_name = tool_use["name"]
                        tool_input = tool_use.get("input", {})
                        tool_use_id = tool_use["toolUseId"]

                        logger.info(f"Executing tool: {tool_name}({json.dumps(tool_input)})")

                        # Execute the tool
                        result = execute_tool(tool_name, tool_input)
                        result_json = json.dumps(result, default=str)

                        # Track for response
                        tools_used.append(ToolCall(
                            tool_name=tool_name,
                            arguments=tool_input,
                            result_summary=result_json[:500],  # truncate for response
                        ))

                        # Build tool result for next iteration
                        tool_results.append({
                            "toolUseId": tool_use_id,
                            "content": [{"json": result}],
                        })

                        assistant_content.append(block)
                    else:
                        assistant_content.append(block)

                # Append assistant message (with tool use blocks) and tool results
                messages.append({"role": "assistant", "content": assistant_content})
                messages.append({
                    "role": "user",
                    "content": [{"toolResult": tr} for tr in tool_results],
                })

            elif stop_reason == "end_turn" or stop_reason == "stop":
                # Final text response
                text_parts = [
                    block["text"]
                    for block in content_blocks
                    if "text" in block
                ]
                answer = "\n".join(text_parts) if text_parts else "I processed your request but have no additional information to share."

                # Clean thinking tags if present (Qwen sometimes wraps reasoning in <think> tags)
                answer = self._clean_thinking_tags(answer)
                return answer

            else:
                # Unexpected stop reason
                logger.warning(f"Unexpected stop reason: {stop_reason}")
                text_parts = [b["text"] for b in content_blocks if "text" in b]
                return "\n".join(text_parts) if text_parts else "Request processed."

        # Max iterations reached
        logger.warning("Max tool iterations reached")
        return (
            "I've performed several actions to answer your question. "
            "Here's what I found so far based on the tools I used. "
            "Please let me know if you need more specific information."
        )

    def _call_bedrock(self, messages: list[dict]) -> dict:
        """
        Call the Bedrock Converse API with or without tool config.
        """
        kwargs = {
            "modelId": self.model_id,
            "messages": messages,
            "system": [{"text": SYSTEM_PROMPT}],
            "inferenceConfig": {
                "temperature": MODEL_TEMPERATURE,
                "maxTokens": MODEL_MAX_TOKENS,
            },
        }

        if self._tool_use_supported:
            kwargs["toolConfig"] = {"tools": TOOL_SPECS}

        return self.client.converse(**kwargs)

    async def _run_prompt_based_fallback(
        self, messages: list[dict], tools_used: list[ToolCall]
    ) -> str:
        """
        Fallback: embed tool definitions in the prompt and parse JSON tool calls
        from the model's text output. Used when the model doesn't support native
        tool use via the Converse API.
        """
        # Build a tool-description prompt
        tool_descriptions = []
        for spec in TOOL_SPECS:
            ts = spec["toolSpec"]
            tool_descriptions.append(
                f"- **{ts['name']}**: {ts['description']}\n"
                f"  Parameters: {json.dumps(ts['inputSchema']['json']['properties'], indent=2)}"
            )

        fallback_system = (
            SYSTEM_PROMPT
            + "\n\n## Available Tools\n"
            + "\n".join(tool_descriptions)
            + "\n\n## How to Call Tools\n"
            "When you need to use a tool, respond with EXACTLY this JSON format on its own line:\n"
            '```json\n{"tool": "tool_name", "args": {"param": "value"}}\n```\n'
            "After I provide the tool result, continue your response.\n"
            "If you don't need a tool, just respond normally.\n"
        )

        try:
            response = self.client.converse(
                modelId=self.model_id,
                messages=messages,
                system=[{"text": fallback_system}],
                inferenceConfig={
                    "temperature": MODEL_TEMPERATURE,
                    "maxTokens": MODEL_MAX_TOKENS,
                },
            )

            output = response.get("output", {}).get("message", {})
            content_blocks = output.get("content", [])
            text = "\n".join(b.get("text", "") for b in content_blocks)
            text = self._clean_thinking_tags(text)

            # Try to parse tool calls from the response
            import re
            tool_pattern = re.compile(r'```json\s*\n?\s*(\{[^`]+\})\s*\n?\s*```', re.DOTALL)
            match = tool_pattern.search(text)

            if match:
                try:
                    tool_call = json.loads(match.group(1))
                    tool_name = tool_call.get("tool", "")
                    tool_args = tool_call.get("args", {})

                    result = execute_tool(tool_name, tool_args)
                    result_json = json.dumps(result, default=str)

                    tools_used.append(ToolCall(
                        tool_name=tool_name,
                        arguments=tool_args,
                        result_summary=result_json[:500],
                    ))

                    # Remove the tool call from response and add the result context
                    text_before = text[:match.start()].strip()
                    text_after = text[match.end():].strip()

                    # Call model again with the tool result
                    messages.append({"role": "assistant", "content": [{"text": text}]})
                    messages.append({
                        "role": "user",
                        "content": [{"text": f"Tool result for {tool_name}: {result_json}"}],
                    })

                    response2 = self.client.converse(
                        modelId=self.model_id,
                        messages=messages,
                        system=[{"text": fallback_system}],
                        inferenceConfig={
                            "temperature": MODEL_TEMPERATURE,
                            "maxTokens": MODEL_MAX_TOKENS,
                        },
                    )
                    output2 = response2.get("output", {}).get("message", {})
                    text2 = "\n".join(b.get("text", "") for b in output2.get("content", []))
                    return self._clean_thinking_tags(text2)
                except (json.JSONDecodeError, KeyError):
                    pass  # Fall through to return raw text

            return text

        except Exception as e:
            logger.error(f"Fallback also failed: {e}")
            return f"I'm sorry, I couldn't process your request. Error: {str(e)}"

    @staticmethod
    def _clean_thinking_tags(text: str) -> str:
        """
        Remove <think>...</think> blocks that Qwen models sometimes include.
        These contain internal reasoning that shouldn't be shown to users.
        """
        import re
        # Remove <think> blocks (including multiline)
        cleaned = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
        # Clean up extra whitespace
        cleaned = cleaned.strip()
        return cleaned if cleaned else text


# Singleton agent instance
agent = EnterpriseAgent()
