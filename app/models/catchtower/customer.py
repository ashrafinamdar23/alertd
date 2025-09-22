from sqlalchemy import Column, Integer, String
from app.db.base import Base

class Customer(Base):
    __tablename__ = "customer"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), unique=True, nullable=False)

    def __repr__(self):
        return f"<Customer(id={self.id}, name={self.name!r})>"

    @classmethod
    def list_meta(cls) -> dict:
        return {
            "title": "Customers",
            "add_label": "Add Customer",
            "add_url": "/api/catchtower/customers/add",
            "table_columns": [
                {"key": "id", "label": "ID"},
                {"key": "name", "label": "Customer Name"},
            ],
            "actions": [
                {
                    "name": "edit",
                    "label": "Edit",
                    "icon": "pencil",
                    "url_template": "/api/catchtower/customers/{id}/edit",
                    "type": "modal",
                },
                {
                    "name": "delete",
                    "label": "Delete",
                    "method": "DELETE",
                    "icon": "trash",
                    "url_template": "/api/catchtower/customers/{id}/delete",
                    "type": "confirm",
                    "confirm_message": "Are you sure you want to delete this customer?",
                },
            ],
            "pagination": {"default_page_size": 10}
        }

    @staticmethod
    def update_fields(customer):
        return [
            {
                "name": "name",
                "type": "text",
                "label": "Customer Name",
                "required": True,
                "value": customer.name,
                "placeholder": "Enter customer name"
            }
        ]
