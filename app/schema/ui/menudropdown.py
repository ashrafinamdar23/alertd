from pydantic import BaseModel, Field
from typing import List, Optional

class MenuDropdownCreateRequest(BaseModel):
    label: str
    icon: Optional[str] = ""
    url: Optional[str] = "#"
    option_ids: List[int]


class MenuDropdownUpdateRequest(BaseModel):
    label: str = Field(..., max_length=128)
    icon: Optional[str] = Field(None, max_length=64)
    url: Optional[str] = Field(None, max_length=256)
    option_ids: List[int] = Field(..., description="List of MenuUnit IDs for this dropdown")