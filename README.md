# Enterprise AI Assistant

An enterprise AI assistant built with **FastAPI** and **AWS Bedrock (Qwen)** that answers business queries and performs enterprise actions using an agentic tool-calling architecture.

## Features

- Agentic tool calling with AWS Bedrock
- Multi-turn conversation memory
- Automatic fallback for models without native tool support
- REST API built with FastAPI
- Modular business tool architecture
- Mock enterprise data for demonstration

## Tech Stack

- Python 3.11+
- FastAPI
- AWS Bedrock
- Qwen LLM
- boto3
- Pydantic

## Architecture

```text
Client
   │
   ▼
FastAPI
   │
   ▼
Enterprise Agent
   │
   ├── AWS Bedrock (Qwen)
   └── Business Tools
        ├── Employee Search
        ├── Ticket System
        ├── Knowledge Base
        └── Sales Reports
```

## Available Tools

| Tool | Description |
|------|-------------|
| `search_employees` | Search employees by name, ID, role or department |
| `create_ticket` | Create HR, IT and support tickets |
| `search_knowledge_base` | Search company policies and FAQs |
| `generate_sales_report` | Generate quarterly sales reports |
| `list_open_tickets` | View open tickets |

## Project Structure

```text
enterprise-assistant/
├── main.py
├── agent.py
├── tools.py
├── memory.py
├── mock_data.py
├── schemas.py
├── config.py
├── list_models.py
└── requirements.txt
```

## Getting Started

```bash
git clone <repo-url>
cd enterprise-assistant

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env

aws configure

python main.py
```

API: `http://localhost:8000`

Swagger: `http://localhost:8000/docs`

## Sample Request

```json
{
  "question": "Show me information about Priya Sharma",
  "session_id": null
}
```

## Future Improvements

- Persistent conversation memory
- RAG with vector database
- Authentication & RBAC
- Docker & Kubernetes deployment
- CI/CD pipeline
- Real enterprise integrations (Jira, Slack, ServiceNow)

---

**Note:** This project uses mock enterprise datasets to demonstrate an agentic AI architecture.
