from uuid import UUID

from server.Models.project import Project
from server.Schemas.project_schema import ProjectIn, ProjectOut


def Project_in_to_Project(project_in: ProjectIn, admin_id: UUID) -> Project:
    return Project(
        project_name=project_in.project_name,
        description=project_in.description,
        admin_id=admin_id,
    )


def Project_to_Project_out(project: Project) -> ProjectOut:
    return ProjectOut(
        id=project.id,
        project_name=project.project_name,
        description=project.description,
        created_at=project.created_at,
        admin_id=project.admin_id,
        admin_name=project.admin_name,
    )
