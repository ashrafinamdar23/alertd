# app/models/ui/navbarmenuitem.py

from sqlalchemy import Column, Integer, String, ForeignKey
from app.db.base import Base

class NavbarMenuItem(Base):
    __tablename__ = "navbar_menuitem"
    id = Column(Integer, primary_key=True, index=True)
    role = Column(String(32), nullable=False, index=True)
    sequence = Column(Integer, nullable=False, default=1)
    type = Column(String(16), nullable=False)  # "link" or "dropdown"
    menu_unit_id = Column(Integer, ForeignKey("menu_unit.id"), nullable=True)
    menu_dropdown_id = Column(Integer, ForeignKey("menu_dropdown.id"), nullable=True)

    def __repr__(self):
        return (
            f"<NavbarMenuItem(id={self.id}, role={self.role!r}, seq={self.sequence}, "
            f"type={self.type!r}, menu_unit_id={self.menu_unit_id}, menu_dropdown_id={self.menu_dropdown_id})>"
        )
        

    @classmethod
    def list_meta(cls, menuunit_options: list, menudropdown_options: list) -> dict:
        """
        meta for NavbarMenuItem listing
        menuunit_options: [{"value": id, "label": "Users", "icon": ..., "url": ...}]
        menudropdown_options: [{"value": id, "label": ..., "icon": ..., "url": ...}]
        """
        return {
            "title": "Navbar Menu Items",
            "add_label": "Add Navbar Menu Item",
            "add_url": "/api/ui/navbarmenuitems/add",
            "table_columns": [
                {"key": "id", "label": "ID"},
                {"key": "role", "label": "Role"},
                {"key": "sequence", "label": "Sequence"},
                {"key": "type", "label": "Type"},
                {"key": "menuunit", "label": "Menu Link"},         # Will show label+url+icon in frontend
                {"key": "menudropdown", "label": "Dropdown Menu"}, # Will show label+url+icon in frontend
            ],
            "actions": [
                {
                    "name": "edit",
                    "label": "Edit",
                    "icon": "pencil",
                    "url_template": "/api/ui/navbarmenuitems/{id}/edit",
                    "type": "modal",
                },
                {
                    "name": "delete",
                    "label": "Delete",
                    "icon": "trash",
                    "method": "DELETE",
                    "url_template": "/api/ui/navbarmenuitems/{id}/delete",
                    "type": "confirm",
                    "confirm_message": "Are you sure you want to delete this menu item?",
                },
            ],
            "pagination": {"default_page_size": 10},
            # Optionally you can include filtering options here:
            # "filters": [
            #     {"name": "role", "type": "select", "label": "Role", "options": [
            #         {"value": "admin", "label": "Admin"},
            #         {"value": "user", "label": "User"},
            #         {"value": "viewer", "label": "Viewer"}
            #     ]}
            # ]
        }

    @classmethod
    def create_fields(cls, menu_units, dropdowns):
        return [
            {
                "name": "sequence",
                "type": "number",
                "label": "Sequence",
                "required": True,
                "placeholder": "Order in Navbar"
            },
            {
                "name": "type",
                "type": "select",
                "label": "Type",
                "required": True,
                "options": [
                    {"value": "link", "label": "Link"},
                    {"value": "dropdown", "label": "Dropdown"}
                ]
            },
            {
                "name": "role",
                "type": "select",
                "label": "Role",
                "required": True,
                "options": [
                    {"value": "admin", "label": "Admin"},
                    {"value": "user", "label": "User"},
                    {"value": "viewer", "label": "Viewer"}
                ]
            },
            {
                "name": "menu_unit_id",
                "type": "select",
                "label": "Menu Link",
                "required": False,
                "options": [
                    {"value": mu.id, "label": f"{mu.label} ({mu.url})"} for mu in menu_units
                ],
                "visible_if": {"type": "link"}
            },
            {
                "name": "menu_dropdown_id",
                "type": "select",
                "label": "Dropdown",
                "required": False,
                "options": [
                    {"value": d.id, "label": d.label} for d in dropdowns
                ],
                "visible_if": {"type": "dropdown"}
            }
        ]
    


