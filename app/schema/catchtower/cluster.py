from pydantic import BaseModel, Field
from typing import Optional


class ClusterBase(BaseModel):
    customer_id: int = Field(..., description="ID of the associated customer")
    name: str = Field(..., description="Unique name of the cluster")
    product: str = Field(default="OBP", description="Product type (OBP or OCE)")
    jira_customer_name: str = Field(..., description="Jira customer name")
    jira_customer_id: str = Field(..., description="Jira customer ID")
    type: str = Field(default="GCP", description="Cluster type")


class ClusterCreateRequest(ClusterBase):
    pass


class ClusterUpdateRequest(ClusterBase):
    pass


class ClusterListItem(BaseModel):
    id: int
    name: str
    product: str
    type: str
    jira_customer_name: str
    jira_customer_id: str
    customer: str  # Represented as string label in UI

    class Config:
        orm_mode = True
