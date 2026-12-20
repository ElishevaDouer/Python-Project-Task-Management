from uuid import UUID

from server.Models.project import ProjectNotFound
from server.Models.user import User
from server.Repositories.interfaces.interface_project_repository import (
    I_Project_Repository,
)
from server.Schemas.project_schema import (
    ProjectIn,
    ProjectOut,
    ProjectUpdate,
)
from server.Services.Map.Project_Map import (
    Project_in_to_Project,
    Project_to_Project_out,
)


class Project_Service:
    def __init__(self, repo: I_Project_Repository):
        self.repo = repo

    def get_project(self, project_id: UUID) -> ProjectOut:
        project = self.repo.get_project(project_id)
        if project is None:
            raise ProjectNotFound(project_id)
        return Project_to_Project_out(project)

    def get_all_projects(self) -> list[ProjectOut]:
        projects = self.repo.get_all_project()
        return [Project_to_Project_out(project) for project in projects]

    def add_project(
        self,
        project_in: ProjectIn,
        current_user: User,
    ) -> ProjectOut:
        project = Project_in_to_Project(project_in, current_user.id)
        project.admin_name = current_user.name
        created = self.repo.add_project(project)
        return Project_to_Project_out(created)

    def update_project(
        self,
        project_id: UUID,
        project_in: ProjectUpdate,
    ) -> ProjectOut:
        existing = self.repo.get_project(project_id)
        if existing is None:
            raise ProjectNotFound(project_id)

        if project_in.project_name is not None:
            existing.project_name = project_in.project_name
        if project_in.description is not None:
            existing.description = project_in.description

        updated = self.repo.update_project(existing)
        return Project_to_Project_out(updated)

    def delete_project(self, project_id: UUID) -> None:
        self.repo.delete_project(project_id)
