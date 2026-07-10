
import logging
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from config import BEDROCK_MODEL_ID, AWS_REGION
from schemas import AskRequest, AskResponse, HealthResponse
from agent import agent, list_available_qwen_models

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-8s │ %(name)s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ── FastAPI App ──────────────────────────────────────────────────────────────
app = FastAPI(
    title="AcmeCorp Enterprise AI Assistant",
    description=(
        "An AI-powered enterprise assistant that can answer questions and "
        "perform business actions (create tickets, look up employees, "
        "generate reports, search policies) using AWS Bedrock + Qwen."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest):
    logger.info(f"Question received: {request.question[:100]}...")

    try:
        answer, session_id, tools_used, elapsed_ms = await agent.process_question(
            question=request.question,
            session_id=request.session_id,
        )
    except Exception as e:
        logger.exception("Agent processing failed")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process your question: {str(e)}",
        )

    logger.info(
        f"Response generated in {elapsed_ms:.0f}ms | "
        f"Tools used: {[t.tool_name for t in tools_used]} | "
        f"Session: {session_id}"
    )

    return AskResponse(
        answer=answer,
        session_id=session_id,
        tools_used=tools_used,
        processing_time_ms=round(elapsed_ms, 2),
    )


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        model_id=BEDROCK_MODEL_ID,
        region=AWS_REGION,
        timestamp=datetime.now().isoformat(),
    )


@app.get("/models")
async def models():
    """List available Qwen models on Bedrock in the configured region."""
    available = list_available_qwen_models()
    return {
        "region": AWS_REGION,
        "configured_model": BEDROCK_MODEL_ID,
        "available_qwen_models": available,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
