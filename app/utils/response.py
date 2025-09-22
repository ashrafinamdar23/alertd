# app/utils/response.py

from typing import Any, Optional
from pydantic import BaseModel

class APIResponse(BaseModel):
    status: str            # "success" or "failed"
    msg: str
    data: Optional[Any] = None