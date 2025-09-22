from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Index
from app.db.base import Base

class Alert(Base):
    __tablename__ = "alert"

    id = Column(Integer, primary_key=True, index=True)

    customer = Column(String(128), nullable=False, index=True)
    cluster = Column(String(128), nullable=False, index=True)
    product = Column(String(200), nullable=True)
    application = Column(String(200), nullable=True)
    component = Column(String(200), nullable=True)
    network_element = Column(String(256), nullable=True)

    alert_name = Column(String(512), nullable=False, index=True)
    alert_description = Column(Text, nullable=True)
    alert_tags = Column(String(256), nullable=True)
    alert_type = Column(String(200), nullable=True)
    alert_url = Column(String(200), nullable=True)
    alert_netime = Column(String(200), nullable=True)

    severity = Column(String(200), nullable=True, index=True)
    source = Column(String(200), nullable=True)
    status = Column(String(128), nullable=True, index=True)
    incident_id = Column(String(128), nullable=True)
    reason = Column(String(256), nullable=True)

    timestamp = Column(DateTime, nullable=False, index=True, default=datetime.utcnow)

    # SQLAlchemy Indexes (composite/individual)
    __table_args__ = (
        Index("ix_alerts_customer", "customer"),
        Index("ix_alerts_cluster", "cluster"),
        Index("ix_alerts_network_element", "network_element"),
        Index("ix_alerts_alert_name", "alert_name"),
        Index("ix_alerts_severity", "severity"),
        Index("ix_alerts_status", "status"),
        Index("ix_alerts_incident_id", "incident_id"),
        Index("ix_alerts_reason", "reason"),
        Index("ix_alerts_product", "product"),
    )

    def __repr__(self):
        return f"<Alert(id={self.id}, alert_name={self.alert_name!r}, customer={self.customer!r}, cluster={self.cluster!r})>"
    
    @classmethod
    def list_meta(cls) -> dict:
        return {
            "title": "Alerts",
            "add_label": None,  # No manual add
            "add_url": None,
            "table_columns": [
                {"key": "id", "label": "ID"},
                {"key": "customer", "label": "Customer"},
                {"key": "cluster", "label": "Cluster"},
                {"key": "network_element", "label": "Network Element"},
                {"key": "alert_name", "label": "Alert Name"},
                {"key": "alert_type", "label": "Alert Type"},
                {"key": "severity", "label": "Severity"},
                {"key": "alert_netime", "label": "Alert NE Time"},
                {"key": "status", "label": "Status"},
                {"key": "incident_id", "label": "Incident ID"},
                {"key": "reason", "label": "Reason"},
            ],
            "actions": [
                {
                    "name": "view",
                    "label": "View",
                    "icon": "eye",
                    "url_template": "/api/catchtower/alerts/{id}",
                    "type": "drawer",  # or "modal" or "page" if needed
                }
            ],
            "pagination": {"default_page_size": 20}
        }
