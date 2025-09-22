from pydantic import BaseModel

class CustomerListItem(BaseModel):
    id: int
    name: str

    @classmethod
    def model_validate(cls, obj):
        return cls(
            id=obj.id,
            name=obj.name
        )


class CustomerCreateRequest(BaseModel):
    name: str


class CustomerUpdateRequest(BaseModel):
    name: str
