"""
Business-action tools available to the AI agent.

Each tool is defined by:
  1. A Bedrock-compatible toolSpec (name, description, input JSON schema)
  2. An execute() function that performs the action on mock data

The agent decides WHICH tool to call and with WHAT arguments.
"""
import json
from datetime import datetime
from typing import Any

from mock_data import (
    EMPLOYEES,
    TICKETS,
    SALES_DATA,
    KNOWLEDGE_BASE,
    next_ticket_id,
)


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL EXECUTION FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def search_employees(query: str) -> dict:
    """
    Search the employee directory by name, department, role, or employee ID.
    """
    query_lower = query.lower()
    matches = [
        emp
        for emp in EMPLOYEES
        if query_lower in emp["name"].lower()
        or query_lower in emp["department"].lower()
        or query_lower in emp["role"].lower()
        or query_lower in emp["employee_id"].lower()
        or query_lower in emp["location"].lower()
    ]

    if not matches:
        return {"found": False, "message": f"No employees found matching '{query}'."}

    return {"found": True, "count": len(matches), "employees": matches}


def create_ticket(title: str, description: str, priority: str, department: str) -> dict:
    """
    Create a new support ticket in the ticketing system.
    """
    valid_priorities = ["low", "medium", "high", "critical"]
    if priority.lower() not in valid_priorities:
        priority = "medium"  # default fallback

    ticket = {
        "ticket_id": next_ticket_id(),
        "title": title,
        "description": description,
        "priority": priority.lower(),
        "status": "open",
        "assigned_to": "Unassigned",
        "created_at": datetime.now().isoformat(),
        "department": department,
    }

    # Auto-assign based on department
    dept_lower = department.lower()
    for emp in EMPLOYEES:
        if dept_lower in emp["department"].lower() and ("lead" in emp["role"].lower() or "manager" in emp["role"].lower()):
            ticket["assigned_to"] = emp["name"]
            break

    TICKETS.append(ticket)
    return {"success": True, "ticket": ticket}


def generate_sales_report(quarter: int, year: int) -> dict:
    """
    Generate a sales report for the specified quarter and year.
    """
    key = (quarter, year)
    if key not in SALES_DATA:
        available = [f"Q{q} {y}" for (q, y) in SALES_DATA.keys()]
        return {
            "found": False,
            "message": f"No sales data for Q{quarter} {year}. Available: {', '.join(available)}",
        }

    data = SALES_DATA[key]
    return {"found": True, "report": data}


def search_knowledge_base(query: str) -> dict:
    """
    Search the company knowledge base (FAQ, policies, procedures).
    Uses simple keyword matching – in production this would be vector search / RAG.
    """
    query_lower = query.lower()
    query_words = set(query_lower.split())

    scored_results = []
    for article in KNOWLEDGE_BASE:
        # Score by keyword overlap
        keyword_hits = sum(1 for kw in article["keywords"] if kw in query_lower)
        title_match = 1 if any(w in article["title"].lower() for w in query_words) else 0
        content_match = sum(1 for w in query_words if w in article["content"].lower())

        score = keyword_hits * 3 + title_match * 2 + content_match
        if score > 0:
            scored_results.append((score, article))

    scored_results.sort(key=lambda x: x[0], reverse=True)

    if not scored_results:
        return {"found": False, "message": f"No knowledge base articles found for '{query}'."}

    # Return top 3 results
    top_results = [
        {"id": art["id"], "title": art["title"], "category": art["category"], "content": art["content"]}
        for _, art in scored_results[:3]
    ]

    return {"found": True, "count": len(top_results), "articles": top_results}


def list_open_tickets(department: str = None) -> dict:
    """
    List open tickets, optionally filtered by department.
    """
    if department:
        open_tickets = [
            t for t in TICKETS
            if t["status"] in ("open", "in_progress")
            and department.lower() in t["department"].lower()
        ]
    else:
        open_tickets = [t for t in TICKETS if t["status"] in ("open", "in_progress")]

    return {"count": len(open_tickets), "tickets": open_tickets}


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL REGISTRY – maps tool names → (execute_fn, bedrock_tool_spec)
# ═══════════════════════════════════════════════════════════════════════════════

TOOL_SPECS = [
    {
        "toolSpec": {
            "name": "search_employees",
            "description": (
                "Search the employee directory by name, department, role, location, "
                "or employee ID. Use this when the user asks about a specific person "
                "or wants to find people in a team/department."
            ),
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search term: employee name, department, role, location, or ID.",
                        }
                    },
                    "required": ["query"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "create_ticket",
            "description": (
                "Create a new support/IT/HR ticket. Use this when the user reports "
                "an issue, requests an action, or needs something to be tracked."
            ),
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Short title for the ticket.",
                        },
                        "description": {
                            "type": "string",
                            "description": "Detailed description of the issue or request.",
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high", "critical"],
                            "description": "Ticket priority level.",
                        },
                        "department": {
                            "type": "string",
                            "description": "Department the ticket belongs to (e.g., Infrastructure, HR, Engineering).",
                        },
                    },
                    "required": ["title", "description", "priority", "department"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "generate_sales_report",
            "description": (
                "Generate a sales performance report for a given quarter and year. "
                "Use this when the user asks about revenue, deals, sales metrics, "
                "or business performance."
            ),
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "quarter": {
                            "type": "integer",
                            "description": "Quarter number (1-4).",
                            "minimum": 1,
                            "maximum": 4,
                        },
                        "year": {
                            "type": "integer",
                            "description": "Year (e.g. 2026).",
                        },
                    },
                    "required": ["quarter", "year"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "search_knowledge_base",
            "description": (
                "Search the company knowledge base for policies, procedures, and FAQs. "
                "Use this when the user asks about company rules, HR policies, IT procedures, "
                "leave policy, expense reimbursement, or any operational questions."
            ),
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query for the knowledge base.",
                        }
                    },
                    "required": ["query"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "list_open_tickets",
            "description": (
                "List all open and in-progress tickets, optionally filtered by department. "
                "Use this when the user asks about pending issues, open tickets, or workload."
            ),
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "department": {
                            "type": "string",
                            "description": "Optional department filter.",
                        }
                    },
                    "required": [],
                }
            },
        }
    },
]

# Execution dispatch table
TOOL_EXECUTORS = {
    "search_employees": lambda args: search_employees(**args),
    "create_ticket": lambda args: create_ticket(**args),
    "generate_sales_report": lambda args: generate_sales_report(**args),
    "search_knowledge_base": lambda args: search_knowledge_base(**args),
    "list_open_tickets": lambda args: list_open_tickets(**args),
}


def execute_tool(tool_name: str, arguments: dict) -> dict:
    """
    Execute a tool by name with the given arguments.
    Returns the tool's result or an error dict.
    """
    executor = TOOL_EXECUTORS.get(tool_name)
    if not executor:
        return {"error": f"Unknown tool: {tool_name}"}
    try:
        return executor(arguments)
    except Exception as e:
        return {"error": f"Tool '{tool_name}' failed: {str(e)}"}
