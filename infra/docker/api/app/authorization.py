"""Centralized project and document authorization decisions."""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Document, DocumentPermission, Project, ProjectMember, User


PRIVILEGED_ROLES = {"administrator", "it_admin"}


def can_access_project(session: Session, user: User, project: Project) -> bool:
    if user.role.name in PRIVILEGED_ROLES:
        return True
    if user.role.name == "manager" and user.employee and user.employee.department_id == project.department_id:
        return True
    return session.scalar(
        select(ProjectMember.id).where(
            ProjectMember.project_id == project.id,
            ProjectMember.user_id == user.id,
        )
    ) is not None


def authorized_projects(session: Session, user: User) -> list[Project]:
    if user.role.name in PRIVILEGED_ROLES:
        return list(session.scalars(select(Project).order_by(Project.name)))
    member_project_ids = select(ProjectMember.project_id).where(ProjectMember.user_id == user.id)
    conditions = [Project.id.in_(member_project_ids)]
    if user.role.name == "manager" and user.employee:
        conditions.append(Project.department_id == user.employee.department_id)
    return list(session.scalars(select(Project).where(or_(*conditions)).order_by(Project.name)))


def can_access_document(session: Session, user: User, document: Document) -> bool:
    if user.role.name in PRIVILEGED_ROLES or document.classification == "internal":
        return True
    if document.project and can_access_project(session, user, document.project):
        return True
    conditions = [
        DocumentPermission.user_id == user.id,
        DocumentPermission.role_id == user.role_id,
    ]
    if user.employee:
        conditions.append(DocumentPermission.department_id == user.employee.department_id)
    return session.scalar(
        select(DocumentPermission.id).where(
            DocumentPermission.document_id == document.id,
            or_(*conditions),
        )
    ) is not None


def authorized_documents(session: Session, user: User) -> list[Document]:
    return [
        document
        for document in session.scalars(select(Document).order_by(Document.title, Document.id))
        if can_access_document(session, user, document)
    ]
