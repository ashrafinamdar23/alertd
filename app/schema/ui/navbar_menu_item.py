from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator

class NavbarMenuItemCreateRequest(BaseModel):
    sequence: int = Field(..., description="Order of appearance")
    type: Literal["link", "dropdown"]
    menu_unit_id: Optional[int] = Field(None, description="MenuUnit ID (if type is link)")
    menu_dropdown_id: Optional[int] = Field(None, description="MenuDropdown ID (if type is dropdown)")
    role: str = Field(..., description="Role this menu item is for")


    @field_validator("menu_unit_id", mode="before")
    @classmethod
    def parse_menu_unit_id(cls, v):
        if v in (None, ""):
            return None
        return int(v)

    @field_validator("menu_dropdown_id", mode="before")
    @classmethod
    def parse_menu_dropdown_id(cls, v):
        if v in (None, ""):
            return None
        return int(v)