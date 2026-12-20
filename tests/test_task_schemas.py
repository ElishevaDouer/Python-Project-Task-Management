import pytest
from pydantic import ValidationError

from server.Schemas.task_schema import TaskReturnIn, TaskUpdate


def test_task_return_schema_accepts_nonblank_comment():
    request = TaskReturnIn(content="  Please add the missing details.  ")

    assert request.content == "Please add the missing details."


@pytest.mark.parametrize("content", ["", " ", "   \n"])
def test_task_return_schema_rejects_blank_comment(content):
    with pytest.raises(ValidationError):
        TaskReturnIn(content=content)


def test_task_update_rejects_status_and_assignment_fields():
    with pytest.raises(ValidationError):
        TaskUpdate(status="completed")

    with pytest.raises(ValidationError):
        TaskUpdate(developer_id=None)
