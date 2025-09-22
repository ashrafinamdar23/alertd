# app/models/user.py

from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.db.base import Base  # Assuming you have Base from declarative_base()
from typing import List, Dict

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)

    hashed_password = Column(String(255), nullable=False)

    role = Column(String(50), nullable=False, default="viewer")  # user, admin, etc.
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


    @staticmethod
    def create_fields() -> List[Dict]:
        return [
            {"name": "email", "type": "email", "label": "Email", "required": True, "autofocus": True},
            {"name": "full_name", "type": "text", "label": "Full Name", "required": True},
            {"name": "role", "type": "select", "label": "Role", "required": True,
                "options": [
                    {"value": "viewer", "label": "Viewer"},
                    {"value": "user", "label": "User"},
                    {"value": "admin", "label": "Admin"}
                ]},
            {"name": "password", "type": "password", "label": "Initial Password", "required": True},
            {"name": "is_active", "type": "checkbox", "label": "Is Active", "value": True}
        ]
    
    @staticmethod
    def update_fields(user=None) -> List[Dict]:
        # user: existing user instance (optional, for value prefill)
        return [
            {"name": "full_name", "type": "text", "label": "Full Name", "required": True, "value": user.full_name if user else ""},
            {"name": "role", "type": "select", "label": "Role", "required": True,
                "options": [
                    {"value": "viewer", "label": "Viewer"},
                    {"value": "user", "label": "User"},
                    {"value": "admin", "label": "Admin"}
                ],
                "value": user.role if user else "user"
            },
            {"name": "is_active", "type": "checkbox", "label": "Is Active", "value": user.is_active if user else True}
        ]
    
    @staticmethod
    def reset_password_fields(user=None) -> List[Dict]:
        # user: existing user instance (optional, for value prefill)
        return [
            {"name": "password", "type": "password", "label": "New Password", "required": True, "value": "", "placeholder": "Provide New password", "minLength": 8},
        ]
    
 
    
    @staticmethod
    def change_password_fields()-> List[Dict]:
        return [
            {
                "name": "current_password",
                "type": "password",
                "label": "Current Password",
                "required": True,
                "autocomplete": "current-password",
                "placeholder": "Enter your old password"
            },
            {
                "name": "new_password",
                "type": "password",
                "label": "New Password",
                "required": True,
                "autocomplete": "new-password",
                "placeholder": "Enter your new password"
            },
            {
                "name": "confirm_password",
                "type": "password",
                "label": "Confirm New Password",
                "required": True,
                "autocomplete": "new-password",
                "placeholder": "Re-enter your new password"
            },
        ]
    
    @classmethod
    def list_meta(cls) -> dict:
        return {
            "title": "Users",
            "table_columns": [
                {"key": "id", "label": "Id"},
                {"key": "email", "label": "Email"},
                {"key": "full_name", "label": "Full Name"},
                {"key": "role", "label": "Role"},
                {"key": "is_active", "label": "Status", "type": "boolean"},
                {"key": "created_at", "label": "Created At", "type": "datetime"},
            ],
            "add_url": "/api/users/add",
            "add_label": "Add User",
            "actions": [
                {
                    "name": "edit",
                    "label": "Edit",
                    "icon": "edit",
                    "type": "modal",
                    "url_template": "/api/users/{id}/edit"
                },
                {
                    "name": "delete",
                    "label": "Delete",
                    "icon": "trash",
                    "url_template": "/api/users/{id}/delete",
                    "type": "confirm",
                    "method": "DELETE",
                    "confirm_message": "Are you sure you want to delete {email}?"
                },
                {
                    "name": "reset_password",
                    "label": "Reset Password",
                    "icon": "lock",
                    "url_template": "/api/users/{id}/reset_password",
                    "type": "modal",
                    "method": "POST",
                    "confirm_message": "Reset password for {email}?"
                    # You can add "meta_url_template" if you need a different endpoint for modal fields
                }
            ],
            "pagination": {
                "default_page_size": 10,
                "page_size_options": [10, 25, 50]
            },
            "filters": [
                {
                    "key": "role",
                    "label": "Role",
                    "type": "select",
                    "options": [
                        {"value": "viewer", "label": "Viewer"},
                        {"value": "user", "label": "User"},
                        {"value": "admin", "label": "Admin"}
                    ]
                },
                {
                    "key": "is_active",
                    "label": "Status",
                    "type": "select",
                    "options": [
                        {"label": "Active", "value": True},
                        {"label": "Inactive", "value": False},
                    ]
                }
            ],
        }