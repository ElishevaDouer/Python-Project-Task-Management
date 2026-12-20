from abc import ABC, abstractmethod
from uuid import UUID

from server.Models.project import Project


class I_Project_Repository(ABC):
    @abstractmethod
    def get_project(self, project_id: UUID) -> Project | None: ...
    @abstractmethod
    def get_all_project(self) -> list[Project] | None: ...
    @abstractmethod
    def add_project(self, project: Project) -> Project: ...
    @abstractmethod
    def update_project(self, project: Project) -> Project: ...
    @abstractmethod
    def delete_project(self, project_id: UUID) -> Project | None: ...