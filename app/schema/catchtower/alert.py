from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime

class AlertCreateRequest(BaseModel):
    customer: str
    cluster: str
    product: Optional[str] = None
    application: Optional[str] = "Other"
    component: Optional[str] = "Other"
    network_element: Optional[str] = None
    alert_name: str
    alert_description: Optional[str] = None
    alert_tags: Optional[str] = None
    alert_type: Optional[str] = "INFRA"
    alert_url: Optional[str] = "NotProvided"
    alert_netime: Optional[str] = None
    severity: Optional[str] = "MAJOR"
    source: Optional[str] = "other"
    timestamp: Optional[datetime] = None
    status: Optional[str] = "Init"
    incident_id: Optional[str] = "Init"
    reason: Optional[str] = "Init"

    @field_validator("timestamp", mode="before")
    @classmethod
    def default_timestamp(cls, v):
        return v or datetime.now(datetime.timezone.utc)


class AlertListItem(BaseModel):
    id: int
    customer: str
    cluster: str
    network_element: Optional[str] = None
    alert_name: str
    alert_type: Optional[str] = None
    severity: Optional[str] = None
    alert_netime: Optional[str] = None
    status: Optional[str] = None
    incident_id: Optional[str] = None
    reason: Optional[str] = None

    @classmethod
    def model_validate(cls, obj):
        return cls(
            id=obj.id,
            customer=obj.customer,
            cluster=obj.cluster,
            network_element=obj.network_element,
            alert_name=obj.alert_name,
            alert_type=obj.alert_type,
            severity=obj.severity,
            alert_netime=obj.alert_netime,
            status=obj.status,
            incident_id=obj.incident_id,
            reason=obj.reason,
        )


class AlertDetailResponse(BaseModel):
    id: int
    customer: str
    cluster: str
    product: Optional[str]
    application: Optional[str]
    component: Optional[str]
    network_element: Optional[str]
    alert_name: str
    alert_description: Optional[str]
    alert_tags: Optional[str]
    alert_type: Optional[str]
    alert_url: Optional[str]
    alert_netime: Optional[str]
    severity: Optional[str]
    source: Optional[str]
    timestamp: Optional[datetime]
    status: Optional[str]
    incident_id: Optional[str]
    reason: Optional[str]

    @classmethod
    def model_validate(cls, obj):
        return cls(**{field: getattr(obj, field, None) for field in cls.model_fields})