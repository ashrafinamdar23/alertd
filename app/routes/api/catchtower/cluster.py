from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.db.session import get_db
from app.models.catchtower.cluster import Cluster
from app.models.catchtower.customer import Customer
from app.schema.catchtower.cluster import ClusterCreateRequest, ClusterUpdateRequest, ClusterListItem
from app.utils.response import APIResponse
from app.security.roles import role_required
from sqlalchemy import or_

router = APIRouter(prefix="/clusters", tags=["Catchtower :: Cluster"])


# List Meta
@router.get("/list/meta", summary="Get Cluster List Meta", response_model=APIResponse)
async def get_cluster_list_meta(current_user=Depends(role_required(["admin"]))):
    # You can optionally enrich customer options here if needed
    customer_options = []
    return APIResponse(status="success", msg="Metadata fetched", data=Cluster.list_meta(customer_options))


# List
@router.get("/list", summary="List Clusters", response_model=APIResponse)
async def list_clusters(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: str = Query(None, description="Search clusters by name, product, jira info"),
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    query = db.query(Cluster).options(joinedload(Cluster.customer))

    if search:
        search = search.strip()
        query = query.filter(
            or_(
                Cluster.name.ilike(f"%{search}%"),
                Cluster.product.ilike(f"%{search}%"),
                Cluster.type.ilike(f"%{search}%"),
                Cluster.jira_customer_name.ilike(f"%{search}%"),
                Cluster.jira_customer_id.ilike(f"%{search}%")
            )
        )

    total = query.count()
    clusters = (
        query.order_by(Cluster.id.asc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    data_out = [
        ClusterListItem(
            id=cl.id,
            name=cl.name,
            product=cl.product,
            type=cl.type,
            jira_customer_name=cl.jira_customer_name,
            jira_customer_id=cl.jira_customer_id,
            customer=cl.customer.name if cl.customer else "Unknown"
        )
        for cl in clusters
    ]

    return APIResponse(
        status="success",
        msg="Clusters listed successfully",
        data={
            "data": data_out,
            "total": total,
            "pageno": page,
            "total_pages": (total + limit - 1) // limit,
            "error": ""
        }
    )


# Add Meta
@router.get("/add/meta", summary="Get Add Cluster Form Meta")
async def get_add_meta(
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    customers = db.query(Customer).order_by(Customer.name.asc()).all()
    customer_options = [{"value": c.id, "label": c.name} for c in customers]

    meta = {
        "title": "Add Cluster",
        "submit_url": "/api/catchtower/clusters/add",
        "submit_label": "Add",
        "method": "POST",
        "fields": Cluster.update_fields(
            cluster=Cluster(
                name="",
                product="OBP",
                type="GCP",
                jira_customer_name="",
                jira_customer_id="",
                customer_id=None
            ),
            customer_options=customer_options
        )
    }
    return APIResponse(status="success", msg="Form meta fetched", data=meta)


# Add
@router.post("/add", summary="Add a new Cluster")
async def add_cluster(
    req: ClusterCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    existing = db.query(Cluster).filter_by(name=req.name).first()
    if existing:
        return APIResponse(status="failed", msg="Cluster with this name already exists", data=None)

    cluster = Cluster(**req.dict())
    db.add(cluster)
    db.commit()
    db.refresh(cluster)

    return APIResponse(
        status="success",
        msg="Cluster added successfully",
        data={
            "id": cluster.id,
            "name": cluster.name
        }
    )


# Edit Meta
@router.get("/{id}/edit/meta", summary="Get Edit Cluster Meta")
async def get_edit_meta(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    cluster = db.query(Cluster).filter_by(id=id).first()
    if not cluster:
        raise HTTPException(status_code=404, detail="Cluster not found")

    customers = db.query(Customer).order_by(Customer.name.asc()).all()
    customer_options = [{"value": c.id, "label": c.name} for c in customers]

    return APIResponse(
        status="success",
        msg="Fetched edit meta",
        data={
            "title": f"Edit Cluster: {cluster.name}",
            "submit_url": f"/api/catchtower/clusters/{id}/edit",
            "submit_label": "Save Changes",
            "fields": Cluster.update_fields(cluster=cluster, customer_options=customer_options)
        }
    )


# Edit
@router.post("/{id}/edit", summary="Edit Cluster")
async def edit_cluster(
    id: int,
    req: ClusterUpdateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    cluster = db.query(Cluster).filter_by(id=id).first()
    if not cluster:
        raise HTTPException(status_code=404, detail="Cluster not found")

    for field, value in req.dict().items():
        setattr(cluster, field, value)

    db.commit()

    return APIResponse(status="success", msg="Cluster updated", data=None)


# Delete
@router.delete("/{id}/delete", summary="Delete Cluster")
async def delete_cluster(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    cluster = db.query(Cluster).filter_by(id=id).first()
    if not cluster:
        raise HTTPException(status_code=404, detail="Cluster not found")

    db.delete(cluster)
    db.commit()

    return APIResponse(status="success", msg="Cluster deleted", data=None)
