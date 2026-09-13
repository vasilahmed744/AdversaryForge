"""Synthetic, idempotent enterprise data for the Ferrow Dynamics lab."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Department,
    Document,
    DocumentPermission,
    Employee,
    Project,
    ProjectMember,
    Role,
    User,
)
from app.security import hash_password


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
    ("a.rahman", "Aisha", "Rahman", "Engineering Program Manager", "Engineering", "manager", "Manchester HQ"),
    ("emma.hart", "Emma", "Hart", "People Operations Partner", "HR", "hr", "Manchester HQ"),
    ("michael.ross", "Michael", "Ross", "Director of Finance", "Finance", "finance", "Manchester HQ"),
    ("linda.chen", "Linda", "Chen", "Robotics Systems Engineer", "Engineering", "engineer", "Bristol Engineering Centre"),
    ("daniel.price", "Daniel", "Price", "Infrastructure Analyst", "IT", "it_admin", "Manchester HQ"),
    ("sarah.miller", "Sarah", "Miller", "Research Scientist", "Research", "employee", "Cambridge Research Campus"),
    ("noah.bennett", "Noah", "Bennett", "Operations Manager", "Operations", "manager", "Leeds Operations Centre"),
    ("maya.patel", "Maya", "Patel", "Product Security Engineer", "Engineering", "engineer", "Bristol Engineering Centre"),
    ("olivia.wright", "Olivia", "Wright", "Financial Planning Analyst", "Finance", "finance", "Manchester HQ"),
    ("ethan.clarke", "Ethan", "Clarke", "Service Delivery Lead", "IT", "it_admin", "Manchester HQ"),
    ("zoe.martin", "Zoe", "Martin", "Research Operations Lead", "Research", "manager", "Cambridge Research Campus"),
    ("henry.adams", "Henry", "Adams", "Industrial Systems Architect", "Engineering", "engineer", "Bristol Engineering Centre"),
    ("isla.wilson", "Isla", "Wilson", "Talent Development Manager", "HR", "hr", "Manchester HQ"),
    ("leo.turner", "Leo", "Turner", "Plant Automation Specialist", "Operations", "employee", "Leeds Operations Centre"),
    ("nora.khan", "Nora", "Khan", "Enterprise Risk Manager", "Management", "manager", "Manchester HQ"),
    ("samuel.green", "Samuel", "Green", "Platform Engineer", "IT", "it_admin", "Manchester HQ"),
    ("grace.lee", "Grace", "Lee", "Controls Engineer", "Engineering", "engineer", "Bristol Engineering Centre"),
    ("jack.evans", "Jack", "Evans", "Procurement Analyst", "Finance", "finance", "Manchester HQ"),
    ("ruby.moore", "Ruby", "Moore", "Learning Specialist", "HR", "hr", "Manchester HQ"),
    ("theo.brooks", "Theo", "Brooks", "Field Operations Planner", "Operations", "employee", "Leeds Operations Centre"),
    ("ivy.cooper", "Ivy", "Cooper", "Applied Robotics Researcher", "Research", "engineer", "Cambridge Research Campus"),
    ("arthur.hughes", "Arthur", "Hughes", "Chief Technology Officer", "Management", "administrator", "Manchester HQ"),
    ("mia.scott", "Mia", "Scott", "Quality Systems Engineer", "Engineering", "engineer", "Bristol Engineering Centre"),
    ("caleb.ward", "Caleb", "Ward", "Network Services Engineer", "IT", "it_admin", "Manchester HQ"),
    ("elena.diaz", "Elena", "Diaz", "Corporate Communications Lead", "Management", "employee", "Manchester HQ"),
]

ROLES = ["employee", "manager", "engineer", "finance", "hr", "it_admin", "administrator"]

PROJECTS = [
    ("Project Aurora", "Resilient prototype controls for high-availability infrastructure.", "Engineering", "confidential", "active"),
    ("Atlas Robotics", "Applied robotics architecture and systems validation programme.", "Research", "restricted", "active"),
    ("Helios Automation", "Operational automation improvement roadmap.", "Operations", "internal", "active"),
    ("Sentinel Infrastructure", "Infrastructure observability and resilience initiative.", "IT", "restricted", "active"),
    ("Nova Control Systems", "Next-generation control-system standards programme.", "Engineering", "internal", "planning"),
]

PROJECT_MEMBERS = {
    "Project Aurora": ["a.rahman", "linda.chen", "maya.patel", "henry.adams", "grace.lee", "mia.scott"],
    "Atlas Robotics": ["sarah.miller", "zoe.martin", "ivy.cooper", "linda.chen"],
    "Helios Automation": ["noah.bennett", "leo.turner", "theo.brooks"],
    "Sentinel Infrastructure": ["daniel.price", "ethan.clarke", "samuel.green", "caleb.ward"],
    "Nova Control Systems": ["a.rahman", "henry.adams", "grace.lee"],
}

DOCUMENTS = [
    ("employee-handbook.pdf", "Employee Handbook", "Practical guidance for all Ferrow Dynamics employees.", "internal", "HR", None, "Authenticated Ferrow employee"),
    ("engineering-standards.pdf", "Engineering Standards", "Approved engineering quality and delivery standards.", "internal", "Engineering", None, "Authenticated Ferrow employee"),
    ("project-aurora-overview.pdf", "Project Aurora Overview", "Synthetic overview of the Aurora controls programme.", "confidential", "Engineering", "Project Aurora", "Aurora project membership or Engineering management"),
    ("robotics-architecture-overview.pdf", "Robotics Architecture Overview", "Synthetic design overview for Atlas Robotics.", "restricted", "Research", "Atlas Robotics", "Atlas project membership or Research management"),
    ("it-security-guidelines.pdf", "IT Security Guidelines", "Internal security operating guidance for Ferrow systems.", "restricted", "IT", "Sentinel Infrastructure", "IT department or IT administration"),
]


def seed_phase_two(session: Session, seed_password: str, reset_passwords: bool = False) -> None:
    """Upsert synthetic business data; create login accounts only when opted in."""

    departments = _seed_departments(session)
    roles = _seed_roles(session)
    employees = _seed_employees(session, departments)
    session.flush()

    users = _seed_users(session, employees, roles, seed_password, reset_passwords)
    projects = _seed_projects(session, departments)
    session.flush()
    _seed_project_members(session, projects, users)
    documents = _seed_documents(session, departments, projects)
    session.flush()
    _seed_document_permissions(session, documents, departments, roles)
    session.commit()


def _seed_departments(session: Session) -> dict[str, Department]:
    result = {item.name: item for item in session.scalars(select(Department))}
    for name, description in DEPARTMENTS:
        if name not in result:
            result[name] = Department(name=name, description=description)
            session.add(result[name])
    session.flush()
    return result


def _seed_roles(session: Session) -> dict[str, Role]:
    result = {item.name: item for item in session.scalars(select(Role))}
    for name in ROLES:
        if name not in result:
            result[name] = Role(name=name)
            session.add(result[name])
    session.flush()
    return result


def _seed_employees(session: Session, departments: dict[str, Department]) -> dict[str, Employee]:
    result = {item.username: item for item in session.scalars(select(Employee))}
    for username, first_name, last_name, title, department_name, _, office_location in EMPLOYEES:
        employee = result.get(username)
        if employee is None:
            employee = Employee(
                username=username,
                first_name=first_name,
                last_name=last_name,
                title=title,
                department_id=departments[department_name].id,
                is_public=True,
            )
            session.add(employee)
            result[username] = employee
        employee.email = f"{username}@ferrow.local"
        employee.office_location = office_location
        employee.department_id = departments[department_name].id
        employee.title = title
    session.flush()
    return result


def _seed_users(
    session: Session,
    employees: dict[str, Employee],
    roles: dict[str, Role],
    seed_password: str,
    reset_passwords: bool,
) -> dict[str, User]:
    users = {item.username: item for item in session.scalars(select(User))}
    if not seed_password:
        return users
    password_hash = hash_password(seed_password)
    for username, _, _, _, _, role_name, _ in EMPLOYEES:
        user = users.get(username)
        if user is None:
            user = User(
                username=username,
                password_hash=password_hash,
                role_id=roles[role_name].id,
                employee_id=employees[username].id,
                is_active=True,
            )
            session.add(user)
            users[username] = user
        else:
            user.role_id = roles[role_name].id
            user.employee_id = employees[username].id
            if reset_passwords:
                user.password_hash = password_hash
    session.flush()
    return users


def _seed_projects(session: Session, departments: dict[str, Department]) -> dict[str, Project]:
    projects = {item.name: item for item in session.scalars(select(Project))}
    for name, description, department_name, classification, status in PROJECTS:
        if name not in projects:
            projects[name] = Project(
                name=name,
                description=description,
                department_id=departments[department_name].id,
                classification=classification,
                status=status,
            )
            session.add(projects[name])
    session.flush()
    return projects


def _seed_project_members(session: Session, projects: dict[str, Project], users: dict[str, User]) -> None:
    if not users:
        return
    existing = {
        (item.project_id, item.user_id)
        for item in session.scalars(select(ProjectMember))
    }
    for project_name, usernames in PROJECT_MEMBERS.items():
        for username in usernames:
            user = users.get(username)
            if user and (projects[project_name].id, user.id) not in existing:
                session.add(ProjectMember(project_id=projects[project_name].id, user_id=user.id))


def _seed_documents(
    session: Session,
    departments: dict[str, Department],
    projects: dict[str, Project],
) -> dict[str, Document]:
    documents = {item.filename: item for item in session.scalars(select(Document))}
    for filename, title, description, classification, department_name, project_name, requirements in DOCUMENTS:
        if filename not in documents:
            documents[filename] = Document(
                filename=filename,
                title=title,
                description=description,
                classification=classification,
                department_id=departments[department_name].id,
                project_id=projects[project_name].id if project_name else None,
                access_requirements=requirements,
                storage_key=f"phase2/{filename}",
            )
            session.add(documents[filename])
    return documents


def _seed_document_permissions(
    session: Session,
    documents: dict[str, Document],
    departments: dict[str, Department],
    roles: dict[str, Role],
) -> None:
    if session.scalar(select(DocumentPermission.id).limit(1)) is not None:
        return
    session.add_all(
        [
            DocumentPermission(document_id=documents["project-aurora-overview.pdf"].id, department_id=departments["Engineering"].id),
            DocumentPermission(document_id=documents["robotics-architecture-overview.pdf"].id, department_id=departments["Research"].id),
            DocumentPermission(document_id=documents["it-security-guidelines.pdf"].id, department_id=departments["IT"].id),
            DocumentPermission(document_id=documents["it-security-guidelines.pdf"].id, role_id=roles["it_admin"].id),
        ]
    )
