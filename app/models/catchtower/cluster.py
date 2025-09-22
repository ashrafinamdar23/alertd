from sqlalchemy import Column, Integer, String, ForeignKey, Index
from sqlalchemy.orm import relationship, validates
from app.db.base import Base
from zoneinfo import ZoneInfo

class Cluster(Base):
    __tablename__ = "cluster"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customer.id"), nullable=False, index=True)
    name = Column(String(128), nullable=False, unique=True, index=True)  # Unique cluster name
    product = Column(String(32), nullable=False, default="OBP", index=True)
    jira_customer_name = Column(String(128), nullable=False)
    jira_customer_id = Column(String(64), nullable=False, index=True)
    type = Column(String(32), nullable=False, default="GCP", index=True)
    timezone = Column(String(64), nullable=False, default="UTC", index=True)

    customer = relationship("Customer", backref="clusters")

    def __repr__(self):
        return (
            f"<Cluster(id={self.id}, name={self.name!r}, product={self.product!r}, "
            f"jira_name={self.jira_customer_name!r}, jira_id={self.jira_customer_id!r}, "
            f"type={self.type!r}, timezone={self.timezone!r}, customer_id={self.customer_id})>"
        )
    
    @validates("timezone")
    def _validate_timezone(self, key, value: str) -> str:
        """Ensure it's a valid IANA timezone."""
        try:
            ZoneInfo(value)  # raises if invalid
        except Exception:
            raise ValueError(f"Invalid IANA timezone: {value!r}")
        return value

    @classmethod
    def list_meta(cls, customer_options: list[dict]) -> dict:
        return {
            "title": "Clusters",
            "add_label": "Add Cluster",
            "add_url": "/api/catchtower/clusters/add",
            "table_columns": [
                {"key": "id", "label": "ID"},
                {"key": "name", "label": "Cluster Name"},
                {"key": "product", "label": "Product"},
                {"key": "type", "label": "Type"},
                {"key": "timezone", "label": "Timezone"},        # <— NEW
                {"key": "jira_customer_name", "label": "Jira Customer Name"},
                {"key": "jira_customer_id", "label": "Jira Customer ID"},
                {"key": "customer", "label": "Customer"},
            ],
            "actions": [
                {
                    "name": "edit",
                    "label": "Edit",
                    "icon": "pencil",
                    "url_template": "/api/catchtower/clusters/{id}/edit",
                    "type": "modal",
                },
                {
                    "name": "delete",
                    "label": "Delete",
                    "icon": "trash",
                    "method": "DELETE",
                    "url_template": "/api/catchtower/clusters/{id}/delete",
                    "type": "confirm",
                    "confirm_message": "Are you sure you want to delete this cluster?",
                },
            ],
            "pagination": {"default_page_size": 10}
        }

    @staticmethod
    def update_fields(cluster, customer_options: list[dict]):
        # You can inject a curated list of timezones into options (see note below)

        return [
            {
                "name": "customer_id",
                "type": "select",
                "label": "Customer",
                "required": True,
                "value": cluster.customer_id,
                "options": customer_options
            },
            {
                "name": "name",
                "type": "text",
                "label": "Cluster Name",
                "required": True,
                "value": cluster.name,
                "placeholder": "e.g. GKE-US-PROD"
            },
            {
                "name": "product",
                "type": "select",
                "label": "Product",
                "required": True,
                "value": cluster.product,
                "options": [
                    {"value": "OBP", "label": "OBP"},
                    {"value": "OCE", "label": "OCE"}
                ]
            },
            {
                "name": "type",
                "type": "select",
                "label": "Cluster Type",
                "required": True,
                "value": cluster.type,
                "options": [
                    {"value": "GCP", "label": "GCP"},
                    {"value": "OpenShift", "label": "OpenShift"},
                    {"value": "VM", "label": "VM"},
                    {"value": "Baremetal", "label": "Baremetal"}
                ]
            },
            {
                "name": "timezone",
                "type": "select",
                "searchable": True,  # <- tells Form.jsx to use CoeSelect
                "label": "Timezone",
                "required": True,
                "value": getattr(cluster, "timezone", None) or "UTC",
                "options_url": "/api/meta/timezones"   # endpoint you just added
            },
            {
                "name": "jira_customer_name",
                "type": "text",
                "label": "Jira Customer Name",
                "required": True,
                "value": cluster.jira_customer_name,
                "placeholder": "e.g. EXITO"
            },
            {
                "name": "jira_customer_id",
                "type": "text",
                "label": "Jira Customer ID",
                "required": True,
                "value": cluster.jira_customer_id,
                "placeholder": "e.g. 12345"
            }
        ]
