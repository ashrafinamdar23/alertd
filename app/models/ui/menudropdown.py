from sqlalchemy import Column, Integer, String, JSON
from app.db.base import Base

class MenuDropdown(Base):
    __tablename__ = "menu_dropdown"

    id = Column(Integer, primary_key=True, index=True)
    label = Column(String(128), nullable=False)
    icon = Column(String(64), nullable=True)
    url = Column(String(256), nullable=True, default="#")
    option_ids = Column(JSON, nullable=False)   # List of MenuUnit ids
    type = Column(String(16), nullable=False, default="dropdown")

    def __repr__(self):
        return (
            f"<MenuDropdown(id={self.id}, label={self.label!r}, url={self.url!r}, "
            f"icon={self.icon!r}, type={self.type!r}, option_ids={self.option_ids!r})>"
        )

    @classmethod
    def list_meta(cls, menuunit_options: list) -> dict:
        """
        menuunit_options: List of {"value": id, "label": label, "icon": icon, "url": url}
        """
        return {
            "title": "Menu Dropdowns",
            "add_label": "Add Dropdown",
            "add_url": "/api/ui/menudropdowns/add",
            "table_columns": [
                {"key": "id", "label": "ID"},
                {"key": "label", "label": "Label"},
                {"key": "icon", "label": "Icon"},
                {"key": "url", "label": "URL"},
                {"key": "options", "label": "Options"},
            ],
            "actions": [
                {
                    "name": "edit",
                    "label": "Edit",
                    "icon": "pencil",
                    "url_template": "/api/ui/menudropdowns/{id}/edit",
                    "type": "modal",
                },
                {
                    "name": "delete",
                    "label": "Delete",
                    "icon": "trash",
                    "method": "DELETE",
                    "url_template": "/api/ui/menudropdowns/{id}/delete",
                    "type": "confirm",
                    "confirm_message": "Are you sure you want to delete this dropdown?",
                },
            ],
            "pagination": {"default_page_size": 10}
        }

    def update_fields(self, menuunit_options: list):
        return [
            {
                "name": "label",
                "type": "text",
                "label": "Label",
                "required": True,
                "value": self.label,
                "placeholder": "Display label (e.g. Admin Menu)"
            },
            {
                "name": "icon",
                "type": "text",
                "label": "Icon",
                "required": False,
                "value": self.icon,
                "placeholder": "Bootstrap Icon (optional)"
            },
            {
                "name": "url",
                "type": "text",
                "label": "URL",
                "required": False,
                "value": self.url,
                "placeholder": "# (or /some/path)"
            },
            {
                "name": "option_ids",
                "type": "multiselect",
                "widget": "transfer",          # tells Form.jsx to use CoeMultiSelect
                "label": "Dropdown Options",
                "required": True,
                "value": self.option_ids,      # This should be a list of ids
                "options": menuunit_options
            },
            # {
            #     "name": "option_ids",
            #     "type": "multiselect",
            #     "label": "Dropdown Options",
            #     "required": True,
            #     "value": self.option_ids,      # This should be a list of ids
            #     "options": menuunit_options
            # },
        ]
    

    @staticmethod
    def create_fields(menuunit_options: list):
        """
        menuunit_options: List of {"value": id, "label": label, ...}
        Used to populate the options for the dropdown (links).
        """
        return [
            {
                "name": "label",
                "type": "text",
                "label": "Label",
                "required": True,
                "value": "",
                "placeholder": "Dropdown label (e.g. Administration)"
            },
            {
                "name": "icon",
                "type": "text",
                "label": "Icon",
                "required": False,
                "value": "",
                "placeholder": "Bootstrap Icon name (e.g. gear)"
            },
            {
                "name": "url",
                "type": "text",
                "label": "URL",
                "required": False,
                "value": "#",
                "placeholder": "# (or leave default)"
            },
            {
                "name": "option_ids",
                "type": "multiselect",
                "widget": "transfer",          # tells Form.jsx to use CoeMultiSelect
                "label": "Dropdown Options",
                "required": True,
                "options": menuunit_options
            },
            {
                "name": "type",
                "type": "select",
                "label": "Type",
                "required": True,
                "value": "dropdown",
                "options": [
                    {"value": "dropdown", "label": "Dropdown"}
                ]
            }
        ]