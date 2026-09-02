"""Synthetic, non-sensitive seed data for Phase 1."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Department, Employee, Role


DEPARTMENTS = [
    ("Engineering", "Designs resilient industrial automation platforms."),
    ("IT", "Operates dependable corporate technology services."),
    ("Finance", "Stewards planning, forecasting, and financial operations."),
    ("HR", "Supports Ferrow Dynamics people and culture."),
    ("Operations", "Delivers safe, reliable customer operations."),
    ("Research", "Explores next-generation robotics and infrastructure systems."),
    ("Management", "Sets enterprise strategy and governance."),
]

EMPLOYEES = [
    ("a.rahman", "Aisha", "Rahman", "Engineering Program Manager", "Engineering"),
    ("emma.hart", "Emma", "Hart", "People Operations Partner", "HR"),
    ("michael.ross", "Michael", "Ross", "Director of Finance", "Finance"),
    ("linda.chen", "Linda", "Chen", "Robotics Systems Engineer", "Engineering"),
    ("daniel.price", "Daniel", "Price", "Infrastructure Analyst", "IT"),
    ("sarah.miller", "Sarah", "Miller", "Research Scientist", "Research"),
    ("noah.bennett", "Noah", "Bennett", "Operations Manager", "Operations"),
    ("maya.patel", "Maya", "Patel", "Product Security Engineer", "Engineering"),
    ("olivia.wright", "Olivia", "Wright", "Financial Planning Analyst", "Finance"),
    ("ethan.clarke", "Ethan", "Clarke", "Service Delivery Lead", "IT"),
    ("zoe.martin", "Zoe", "Martin", "Research Operations Lead", "Research"),
    ("henry.adams", "Henry", "Adams", "Industrial Systems Architect", "Engineering"),
    ("isla.wilson", "Isla", "Wilson", "Talent Development Manager", "HR"),
    ("leo.turner", "Leo", "Turner", "Plant Automation Specialist", "Operations"),
    ("nora.khan", "Nora", "Khan", "Enterprise Risk Manager", "Management"),
    ("samuel.green", "Samuel", "Green", "Platform Engineer", "IT"),
    ("grace.lee", "Grace", "Lee", "Controls Engineer", "Engineering"),
    ("jack.evans", "Jack", "Evans", "Procurement Analyst", "Finance"),
    ("ruby.moore", "Ruby", "Moore", "Learning Specialist", "HR"),
    ("theo.brooks", "Theo", "Brooks", "Field Operations Planner", "Operations"),
    ("ivy.cooper", "Ivy", "Cooper", "Applied Robotics Researcher", "Research"),
    ("arthur.hughes", "Arthur", "Hughes", "Chief Technology Officer", "Management"),
    ("mia.scott", "Mia", "Scott", "Quality Systems Engineer", "Engineering"),
    ("caleb.ward", "Caleb", "Ward", "Network Services Engineer", "IT"),
    ("elena.diaz", "Elena", "Diaz", "Corporate Communications Lead", "Management"),
]

ROLES = ["employee", "manager", "engineer", "finance", "hr", "it_admin", "administrator"]


def seed_phase_one(session: Session) -> None:
    """Insert idempotent public-directory seed data on an empty database."""

    if session.scalar(select(Department.id).limit(1)) is not None:
        return

    departments = [Department(name=name, description=description) for name, description in DEPARTMENTS]
    session.add_all(departments)
    session.flush()
    department_by_name = {department.name: department.id for department in departments}
    session.add_all(Role(name=name) for name in ROLES)
    session.add_all(
        Employee(
            username=username,
            first_name=first_name,
            last_name=last_name,
            title=title,
            department_id=department_by_name[department_name],
            is_public=True,
        )
        for username, first_name, last_name, title, department_name in EMPLOYEES
    )
    session.commit()
