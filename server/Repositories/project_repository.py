from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from server.Models.project import (
    Project,
    ProjectAlreadyExists,
    ProjectInUse,
    ProjectNotFound,
)
from server.Repositories.interfaces.interface_project_repository import (
    I_Project_Repository,
)
from server.Repositories.orm import ProjectRow


class Project_Repository(I_Project_Repository):
    def __init__(self, session: Session):
        self.session = session

    def get_project(self, project_id: UUID) -> Project | None:
        row = self.session.get(ProjectRow, project_id)
        return self._to_entity(row) if row else None

    def get_all_project(self) -> list[Project]:
        rows = self.session.scalars(select(ProjectRow)).all()
        return [self._to_entity(row) for row in rows]

    def add_project(self, project: Project) -> Project:
        row = self._to_row(project)
        self.session.add(row)
        self._commit(project.project_name)
        return self._to_entity(row)

    def update_project(self, project: Project) -> Project:
        row = self.session.get(ProjectRow, project.id)
        if row is None:
            raise ProjectNotFound(project.id)

        row.project_name = project.project_name
        row.description = project.description
        row.admin_id = project.admin_id
        self._commit(project.project_name)
        return self._to_entity(row)

    def delete_project(self, project_id: UUID) -> Project | None:
        row = self.session.get(ProjectRow, project_id)
        if row is None:
            raise ProjectNotFound(project_id)

        project = self._to_entity(row)
        self.session.delete(row)
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise ProjectInUse(project_id)
        return project

    def _commit(self, project_name: str) -> None:
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise ProjectAlreadyExists(project_name)

    @staticmethod
    def _to_entity(row: ProjectRow) -> Project:
        return Project(
            id=row.id,
            project_name=row.project_name,
            description=row.description,
            created_at=row.created_at,
            admin_id=row.admin_id,
            admin_name=row.admin.name,
        )

    @staticmethod
    def _to_row(project: Project) -> ProjectRow:
        return ProjectRow(
            id=project.id,
            project_name=project.project_name,
            description=project.description,
            created_at=project.created_at,
            admin_id=project.admin_id,
        )
