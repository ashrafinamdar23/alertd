from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.catchtower.alert import Alert
from app.schema.catchtower.alert import AlertCreateRequest, AlertDetailResponse, AlertListItem
from app.utils.response import APIResponse
from sqlalchemy import or_
from datetime import datetime, timezone
from sqlalchemy import cast, String
router = APIRouter(prefix="/alerts")







@router.post("/raise", summary="Ingest alert from cluster")
def ingest_alert(
    req: AlertCreateRequest,
    db: Session = Depends(get_db)
):
    # Fallbacks
    description = req.alert_description or req.alert_name
    timestamp = req.timestamp or datetime.now(timezone.utc)
    source = req.source or "other"
    status = req.status or "Init"
    incident_id = req.incident_id or "Init"
    reason = req.reason or "Init"
    alert_type = req.alert_type or "INFRA"

    alert = Alert(
        customer=req.customer,
        cluster=req.cluster,
        product=req.product,
        application=req.application,
        component=req.component,
        network_element=req.network_element,
        alert_name=req.alert_name,
        alert_description=description,
        alert_tags=req.alert_tags,
        alert_type=alert_type,
        alert_url=req.alert_url,
        alert_netime=req.alert_netime,
        severity=req.severity,
        source=source,
        timestamp=timestamp,
        status=status,
        incident_id=incident_id,
        reason=reason,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return APIResponse(status="success", msg="Alert ingested", data={"id": alert.id})


@router.get("/view/{id}", summary="Get alert details", response_model=APIResponse)
def get_alert_detail(id: int, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    detail = AlertDetailResponse.model_validate(alert)


    view_fields = [
        {"key": "id", "label": "ID"},
        {"key": "customer", "label": "Customer"},
        {"key": "cluster", "label": "Cluster"},
        {"key": "product", "label": "Product"},
        {"key": "application", "label": "Application"},
        {"key": "component", "label": "Component"},
        {"key": "network_element", "label": "Network Element"},
        {"key": "alert_name", "label": "Alert Name"},
        {"key": "alert_description", "label": "Alert Description"},
        {"key": "alert_tags", "label": "Alert Tags"},
        {"key": "alert_type", "label": "Alert Type"},
        {"key": "alert_url", "label": "Alert URL"},
        {"key": "alert_netime", "label": "Alert NE Time"},
        {"key": "severity", "label": "Severity"},
        {"key": "source", "label": "Source"},
        {"key": "status", "label": "Status"},
        {"key": "incident_id", "label": "Incident ID"},
        {"key": "reason", "label": "Reason"},
        {"key": "timestamp", "label": "Timestamp"},
    ]

    

    return APIResponse(
        status="success",
        msg="Alert detail fetched",
        data=detail.model_dump(),
        meta={"view_fields": view_fields}
    )

@router.get("/list/meta", summary="Get Alert List Metadata")
def get_alert_list_meta():
    fields = Alert.list_meta()
    return APIResponse(status="success", msg="Metadata fetched", data=fields)


@router.get("/list", summary="List Alerts")
def list_alerts(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    search: str = Query(None, description="Search alerts"),
    db: Session = Depends(get_db)
):
    query = db.query(Alert).order_by(Alert.id.desc())

    if search:
        search = search.strip()
        filters = [
            Alert.customer.ilike(f"%{search}%"),
            Alert.cluster.ilike(f"%{search}%"),
            Alert.alert_name.ilike(f"%{search}%"),
            Alert.network_element.ilike(f"%{search}%"),
            Alert.alert_type.ilike(f"%{search}%"),
            Alert.status.ilike(f"%{search}%"),
            Alert.severity.ilike(f"%{search}%"),
            Alert.incident_id.ilike(f"%{search}%"),
            Alert.alert_netime.ilike(f"%{search}%"),  # ✅ alert_netime is a string
            cast(Alert.timestamp, String).ilike(f"%{search}%"),  # ✅ timestamp is a datetime
        ]

        if search.isdigit():
            filters.append(Alert.id == int(search))

        query = query.filter(or_(*filters))
    
    query = query.limit(200) 

    total = query.count()
    alerts = (
        query
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    data_out = [AlertListItem.model_validate(a).dict() for a in alerts]
    total_pages = (total + limit - 1) // limit

    data = {
        "data": data_out,
        "total": total,
        "pageno": page,
        "total_pages": total_pages,
        "error": "",
    }

    return APIResponse(status="success", msg="Alerts fetched", data=data)
