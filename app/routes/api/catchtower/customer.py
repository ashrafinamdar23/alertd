from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.db.session import get_db
from app.models.catchtower.cluster import Cluster
from app.models.catchtower.customer import Customer
from app.schema.catchtower.customer import CustomerCreateRequest, CustomerUpdateRequest, CustomerListItem
from app.utils.response import APIResponse
from app.security.roles import role_required
from app.deps.logger import get_logger

router = APIRouter(prefix="/customers", tags=["Catchtower :: Customer"])

def _actor_id(user) -> int | None:
    # adjust based on your user object shape
    return getattr(user, "id", None)

# GET /list/meta
@router.get("/list/meta", summary="Get Customer List Meta", response_model=APIResponse)
async def get_customer_list_meta(
    request: Request,
    logger = Depends(get_logger),
    current_user=Depends(role_required(["user", "admin"]))
):
    meta = Customer.list_meta()
    logger.info(
        "customer.list_meta",
        extra={"actor_id": _actor_id(current_user), "path": str(request.url.path), "method": request.method}
    )
    return APIResponse(status="success", msg="Metadata fetched", data=meta)

# GET /list
@router.get("/list", summary="List Customers", response_model=APIResponse)
async def list_customers(
    q: str | None = Query(None, description="Search by name (contains)"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    request: Request = None,
    db: Session = Depends(get_db),
    logger = Depends(get_logger),
    current_user=Depends(role_required(["admin"])),
):
    query = db.query(Customer)
    if q:
        query = query.filter(Customer.name.ilike(f"%{q}%"))

    total = query.count()
    customers = (
        query.order_by(Customer.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    customer_out = [CustomerListItem.model_validate(c) for c in customers]
    total_pages = (total + limit - 1) // limit

    data = {
        "data": customer_out,
        "total": total,
        "pageno": page,
        "total_pages": total_pages,
        "error": ""
    }

    logger.info(
        "customer.list",
        extra={"actor_id": _actor_id(current_user), "path": str(request.url.path), "method": request.method,
               "q": q, "page": page, "limit": limit, "total": total}
    )
    return APIResponse(status="success", msg="Customers listed successfully", data=data)

# GET /add/meta
@router.get("/add/meta", summary="Get Add Customer Form Metadata", response_model=APIResponse)
async def get_add_customer_meta(
    request: Request,
    logger = Depends(get_logger),
    current_user=Depends(role_required(["user", "admin"]))
):
    meta = {
        "title": "Add Customer",
        "submit_url": "/api/catchtower/customers/add",
        "submit_label": "Add",
        "method": "POST",
        "fields": [
            {
                "name": "name",
                "type": "text",
                "label": "Customer Name",
                "required": True,
                "placeholder": "Enter customer name"
            }
        ]
    }
    logger.info("customer.add_meta",
        extra={"actor_id": _actor_id(current_user), "path": str(request.url.path), "method": request.method}
    )
    return APIResponse(status="success", msg="Fetched add customer form meta", data=meta)

# POST /add
@router.post("/add", summary="Add a new Customer", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
async def add_customer(
    req: CustomerCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    logger = Depends(get_logger),
    current_user=Depends(role_required(["user","admin"]))
):
    existing = db.query(Customer).filter_by(name=req.name).first()
    if existing:
        logger.info("customer.add.conflict",
            extra={"actor_id": _actor_id(current_user), "name": req.name, "reason": "duplicate"}
        )
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Customer already exists.")

    customer = Customer(name=req.name)
    db.add(customer)
    try:
        db.commit()
        db.refresh(customer)
        logger.info("customer.add.success",
            extra={"actor_id": _actor_id(current_user), "customer_id": customer.id, "name": customer.name}
        )
        return APIResponse(
            status="success",
            msg="Customer added successfully",
            data=CustomerListItem.model_validate(customer)
        )
    except IntegrityError:
        db.rollback()
        logger.error("customer.add.integrity_error",
            extra={"actor_id": _actor_id(current_user), "name": req.name}, exc_info=True
        )
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Customer already exists.")
    except Exception:
        db.rollback()
        logger.exception("customer.add.error",
            extra={"actor_id": _actor_id(current_user), "name": req.name}
        )
        raise HTTPException(status_code=500, detail="Internal Server Error")

# GET /{id}/edit/meta
@router.get("/{id}/edit/meta", summary="Get Edit Form Metadata", response_model=APIResponse)
async def get_edit_meta(
    id: int,
    request: Request,
    db: Session = Depends(get_db),
    logger = Depends(get_logger),
    current_user=Depends(role_required(["user","admin"]))
):
    customer = db.query(Customer).filter_by(id=id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    logger.info("customer.edit_meta",
        extra={"actor_id": _actor_id(current_user), "customer_id": id, "path": str(request.url.path)}
    )
    return APIResponse(
        status="success",
        msg="Edit form metadata",
        data={
            "title": "Edit Customer",
            "submit_url": f"/api/catchtower/customers/{id}/edit",
            "submit_label": "Save Changes",
            "fields": Customer.update_fields(customer),
        }
    )

# POST /{id}/edit
@router.post("/{id}/edit", summary="Edit an existing Customer", response_model=APIResponse)
async def edit_customer(
    id: int,
    req: CustomerUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
    logger = Depends(get_logger),
    current_user=Depends(role_required(["user","admin"]))
):
    customer = db.query(Customer).filter_by(id=id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Duplicate-name guard (if name is unique)
    if req.name and req.name != customer.name:
        dup = db.query(Customer).filter(Customer.name == req.name, Customer.id != id).first()
        if dup:
            logger.info("customer.edit.conflict",
                extra={"actor_id": _actor_id(current_user), "customer_id": id, "new_name": req.name}
            )
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Another customer with this name exists.")

    customer.name = req.name
    try:
        db.commit()
        logger.info("customer.edit.success",
            extra={"actor_id": _actor_id(current_user), "customer_id": id, "new_name": customer.name}
        )
        return APIResponse(status="success", msg="Customer updated successfully", data=None)
    except IntegrityError:
        db.rollback()
        logger.error("customer.edit.integrity_error",
            extra={"actor_id": _actor_id(current_user), "customer_id": id, "new_name": req.name}, exc_info=True
        )
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Another customer with this name exists.")
    except Exception:
        db.rollback()
        logger.exception("customer.edit.error",
            extra={"actor_id": _actor_id(current_user), "customer_id": id}
        )
        raise HTTPException(status_code=500, detail="Internal Server Error")

# DELETE /{id}/delete
@router.delete("/{id}/delete", summary="Delete Customer", response_model=APIResponse)
async def delete_customer(
    id: int,
    request: Request,
    db: Session = Depends(get_db),
    logger = Depends(get_logger),
    current_user = Depends(role_required(["user","admin"]))
):
    customer = db.query(Customer).filter_by(id=id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Pre-check: give clear message instead of 500
    has_cluster = db.query(Cluster.id).filter(Cluster.customer_id == id).first()
    if has_cluster:
        logger.info("customer.delete.blocked_in_use",
            extra={"actor_id": _actor_id(current_user), "customer_id": id}
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Customer is referenced by clusters. Detach/delete dependents first."
        )

    try:
        db.delete(customer)
        db.commit()
        logger.info("customer.delete.success",
            extra={"actor_id": _actor_id(current_user), "customer_id": id}
        )
        return APIResponse(status="success", msg="Customer deleted successfully", data=None)
    except IntegrityError:
        db.rollback()
        logger.error("customer.delete.integrity_error",
            extra={"actor_id": _actor_id(current_user), "customer_id": id}, exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Customer cannot be deleted due to existing references."
        )
    except Exception:
        db.rollback()
        logger.exception("customer.delete.error",
            extra={"actor_id": _actor_id(current_user), "customer_id": id}
        )
        raise HTTPException(status_code=500, detail="Internal Server Error")
