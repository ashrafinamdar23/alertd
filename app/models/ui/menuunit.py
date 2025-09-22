# app/models/ui/menuunit.py

from sqlalchemy import Column, Integer, String
from app.db.base import Base

class MenuUnit(Base):
    __tablename__ = "menu_unit"

    id = Column(Integer, primary_key=True, index=True)
    label = Column(String(128), nullable=False)
    url = Column(String(256), nullable=False)
    icon = Column(String(64), nullable=True)
    type = Column(String(16), nullable=False, default="link")

    def __repr__(self):
        return (
            f"<MenuUnit(id={self.id}, label={self.label!r}, url={self.url!r}, "
            f"icon={self.icon!r}, type={self.type!r})>"
        )
    


    @classmethod
    def list_meta(cls) -> dict:
        return {
        "title": "Menu Units",
        "add_label": "Add Menu Unit",
        "add_url": "/api/ui/menuunits/add",
        "table_columns": [
            {"key": "id", "label": "ID"},
            {"key": "label", "label": "Label"},
            {"key": "url", "label": "URL"},
            {"key": "icon", "label": "Icon"},
            {"key": "type", "label": "Type"},
        ],
        "actions": [
            {
                "name": "edit",
                "label": "Edit",
                "icon": "pencil",
                "url_template": "/api/ui/menuunits/{id}/edit",
                "type": "modal",
            },
            {
                "name": "delete",
                "label": "Delete",
                "method": "DELETE",
                "icon": "trash",
                "url_template": "/api/ui/menuunits/{id}/delete",
                "type": "confirm",
                "confirm_message": "Are you sure you want to delete this menu unit?",
            },
        ],
        "pagination": {"default_page_size": 10}
    }
    

    @staticmethod
    def update_fields(menuunit):
        return [
            {
                "name": "label",
                "type": "text",
                "label": "Label",
                "required": True,
                "value": menuunit.label,
                "placeholder": "Display label (e.g. Users)"
            },
            {
                "name": "url",
                "type": "text",
                "label": "URL",
                "required": True,
                "value": menuunit.url,
                "placeholder": "/app/users"
            },
            {
                "name": "icon",
                "type": "text",
                "label": "Icon",
                "required": False,
                "value": menuunit.icon,
                "placeholder": "Bootstrap Icon name (e.g. people)"
            },
            {
                "name": "type",
                "type": "select",
                "label": "Type",
                "required": True,
                "value": menuunit.type,
                "options": [
                    {"value": "link", "label": "Link"}
                ]
            }
        ]