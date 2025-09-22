# app/exception.py

from fastapi import HTTPException
from starlette.status import HTTP_403_FORBIDDEN
from app.utils.response import APIResponse

class RoleAuthorizationException(HTTPException):
    def __init__(self, detail: str = "You do not have sufficient permissions"):
        content = APIResponse(
            status="failed",
            msg=detail,
            data=None
        ).dict()
        super().__init__(status_code=HTTP_403_FORBIDDEN, detail=content)


