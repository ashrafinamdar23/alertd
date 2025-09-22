# app/schema/ui/menuunit.py
from pydantic import BaseModel

class MenuUnitListItem(BaseModel):
    id: int
    label: str
    url: str
    icon: str | None = None
    type: str

    @classmethod
    def model_validate(cls, obj):
        # For compatibility with both ORM and dict
        return cls(
            id=obj.id,
            label=obj.label,
            url=obj.url,
            icon=obj.icon,
            type=obj.type,
        )


class MenuUnitCreateRequest(BaseModel):
    label: str
    url: str
    icon: str | None = None
    type: str = "link"


class MenuUnitUpdateRequest(BaseModel):
    label: str
    url: str
    icon: str | None = None
    type: str = "link"