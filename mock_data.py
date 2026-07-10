import uuid
from datetime import datetime, timedelta
from typing import Optional

# EMPLOYEES DATABASE

EMPLOYEES = [
    {
        "employee_id": "EMP001",
        "name": "Priya Sharma",
        "email": "priya.sharma@acmecorp.com",
        "department": "Engineering",
        "role": "Senior Backend Developer",
        "location": "Mumbai",
        "manager": "Rajesh Nair",
        "phone": "+91-98765-43210",
        "joined": "2022-03-15",
        "status": "active",
    },
    {
        "employee_id": "EMP002",
        "name": "Rajesh Nair",
        "email": "rajesh.nair@acmecorp.com",
        "department": "Engineering",
        "role": "Engineering Manager",
        "location": "Mumbai",
        "manager": "Anita Desai",
        "phone": "+91-98765-43211",
        "joined": "2019-07-01",
        "status": "active",
    },
    {
        "employee_id": "EMP003",
        "name": "Anita Desai",
        "email": "anita.desai@acmecorp.com",
        "department": "Engineering",
        "role": "VP of Engineering",
        "location": "Bangalore",
        "manager": "CEO",
        "phone": "+91-98765-43212",
        "joined": "2018-01-10",
        "status": "active",
    },
    {
        "employee_id": "EMP004",
        "name": "Vikram Patel",
        "email": "vikram.patel@acmecorp.com",
        "department": "Infrastructure",
        "role": "DevOps Lead",
        "location": "Hyderabad",
        "manager": "Rajesh Nair",
        "phone": "+91-98765-43213",
        "joined": "2021-05-20",
        "status": "active",
    },
    {
        "employee_id": "EMP005",
        "name": "Meera Joshi",
        "email": "meera.joshi@acmecorp.com",
        "department": "Sales",
        "role": "Regional Sales Manager",
        "location": "Delhi",
        "manager": "Karan Singh",
        "phone": "+91-98765-43214",
        "joined": "2020-11-01",
        "status": "active",
    },
    {
        "employee_id": "EMP006",
        "name": "Karan Singh",
        "email": "karan.singh@acmecorp.com",
        "department": "Sales",
        "role": "Head of Sales",
        "location": "Delhi",
        "manager": "CEO",
        "phone": "+91-98765-43215",
        "joined": "2017-09-15",
        "status": "active",
    },
    {
        "employee_id": "EMP007",
        "name": "Neha Gupta",
        "email": "neha.gupta@acmecorp.com",
        "department": "Human Resources",
        "role": "HR Business Partner",
        "location": "Mumbai",
        "manager": "Sunita Reddy",
        "phone": "+91-98765-43216",
        "joined": "2021-02-28",
        "status": "active",
    },
    {
        "employee_id": "EMP008",
        "name": "Arjun Mehta",
        "email": "arjun.mehta@acmecorp.com",
        "department": "Infrastructure",
        "role": "Senior SRE",
        "location": "Hyderabad",
        "manager": "Vikram Patel",
        "phone": "+91-98765-43217",
        "joined": "2023-01-09",
        "status": "active",
    },
]

# TICKET STORE (mutable)

TICKETS: list[dict] = [
    {
        "ticket_id": "TKT-1001",
        "title": "VPN connection drops intermittently",
        "description": "Multiple users report VPN disconnects during peak hours.",
        "priority": "high",
        "status": "open",
        "assigned_to": "Vikram Patel",
        "created_at": "2026-07-01T10:30:00",
        "department": "Infrastructure",
    },
    {
        "ticket_id": "TKT-1002",
        "title": "Update onboarding document template",
        "description": "HR needs updated offer-letter template with new benefits.",
        "priority": "low",
        "status": "in_progress",
        "assigned_to": "Neha Gupta",
        "created_at": "2026-07-02T14:15:00",
        "department": "Human Resources",
    },
]

_ticket_counter = 1002 


def next_ticket_id() -> str:
    global _ticket_counter
    _ticket_counter += 1
    return f"TKT-{_ticket_counter}"


# SALES DATA

SALES_DATA = {
    (1, 2026): {
        "quarter": "Q1",
        "year": 2026,
        "total_revenue": "₹4.2 Cr",
        "total_deals_closed": 47,
        "avg_deal_size": "₹8.9 L",
        "top_products": ["CloudSync Pro", "DataVault Enterprise", "API Gateway Plus"],
        "growth_vs_prev_quarter": "+12.3%",
        "top_region": "Mumbai",
        "pipeline_value": "₹6.8 Cr",
    },
    (2, 2026): {
        "quarter": "Q2",
        "year": 2026,
        "total_revenue": "₹5.1 Cr",
        "total_deals_closed": 58,
        "avg_deal_size": "₹8.8 L",
        "top_products": ["CloudSync Pro", "SecureAuth 360", "DataVault Enterprise"],
        "growth_vs_prev_quarter": "+21.4%",
        "top_region": "Delhi",
        "pipeline_value": "₹7.5 Cr",
    },
}

# KNOWLEDGE BASE (company FAQ / policies)

KNOWLEDGE_BASE = [
    {
        "id": "KB001",
        "title": "Leave Policy",
        "category": "HR",
        "content": (
            "AcmeCorp provides 24 paid leaves per year (12 casual + 12 sick). "
            "Employees can carry forward up to 6 unused casual leaves. "
            "Maternity leave is 26 weeks and paternity leave is 2 weeks. "
            "Leave requests must be submitted via the HRMS portal at least "
            "3 days in advance for planned leaves."
        ),
        "keywords": ["leave", "holiday", "vacation", "pto", "sick", "casual", "maternity", "paternity"],
    },
    {
        "id": "KB002",
        "title": "Work From Home Policy",
        "category": "HR",
        "content": (
            "AcmeCorp follows a hybrid model: 3 days in-office (Tue/Wed/Thu) "
            "and 2 days remote (Mon/Fri). Fully remote exceptions require VP "
            "approval. Equipment (laptop, monitor) is provided by the company. "
            "Employees must be available on Slack during 10 AM – 6 PM IST."
        ),
        "keywords": ["wfh", "remote", "work from home", "hybrid", "office"],
    },
    {
        "id": "KB003",
        "title": "Expense Reimbursement",
        "category": "Finance",
        "content": (
            "Submit expense claims within 30 days via the Finance portal. "
            "Travel: economy class for domestic, business class for international "
            "(VP+ only). Hotel cap: ₹5,000/night domestic, $200/night international. "
            "Meal cap: ₹500/day domestic travel. Receipts required for all claims "
            "above ₹250."
        ),
        "keywords": ["expense", "reimbursement", "travel", "claim", "receipt", "hotel", "meal"],
    },
    {
        "id": "KB004",
        "title": "IT Support & Escalation",
        "category": "IT",
        "content": (
            "For IT issues: 1) Check the self-service portal first. "
            "2) Raise a ticket via ServiceDesk (helpdesk@acmecorp.com). "
            "3) Critical issues (server down, security breach): call the "
            "NOC hotline at +91-22-9999-0000. SLA: P1 = 1 hour, P2 = 4 hours, "
            "P3 = 1 business day, P4 = 3 business days."
        ),
        "keywords": ["it", "support", "helpdesk", "ticket", "server", "outage", "security", "sla"],
    },
    {
        "id": "KB005",
        "title": "Performance Review Process",
        "category": "HR",
        "content": (
            "Performance reviews happen bi-annually (April and October). "
            "Process: Self-assessment → Manager review → Calibration → "
            "Final rating. Ratings scale: 1 (Needs Improvement) to 5 "
            "(Exceptional). Promotions are announced in May and November. "
            "360° feedback is collected for all managers."
        ),
        "keywords": ["review", "performance", "appraisal", "rating", "promotion", "feedback"],
    },
    {
        "id": "KB006",
        "title": "On-call Rotation Policy",
        "category": "Engineering",
        "content": (
            "Engineering teams follow a weekly on-call rotation. On-call "
            "engineers must respond within 15 minutes for P1 incidents. "
            "Compensation: ₹2,000/weekday on-call, ₹4,000/weekend on-call. "
            "On-call swap requests must be approved by the team lead at least "
            "48 hours in advance."
        ),
        "keywords": ["on-call", "oncall", "rotation", "incident", "pager", "alert"],
    },
]
