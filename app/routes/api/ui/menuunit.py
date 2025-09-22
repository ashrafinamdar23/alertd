# app/api/ui/menuunit.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.ui.menuunit import MenuUnit
from app.schema.ui.menuunit import MenuUnitCreateRequest, MenuUnitListItem, MenuUnitUpdateRequest  # We'll define below
from app.security.roles import role_required
from app.utils.response import APIResponse
from app.security import auth

router = APIRouter(prefix="/menuunits")

# Endpoint 1: List Meta
@router.get("/list/meta", summary="Get MenuUnit List Meta", response_model=APIResponse)
async def get_menuunit_list_meta(current_user=Depends(role_required(["admin"]))):
    meta = MenuUnit.list_meta()
    return APIResponse(status="success", msg="Metadata fetched", data=meta)

# Endpoint 2: List all (paginated)
@router.get("/list", summary="List Menu Units", response_model=APIResponse)
async def list_menuunits(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"])),
):
    query = db.query(MenuUnit)
    total = query.count()
    menuunits = (
        query
        .order_by(MenuUnit.id.asc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    # Convert to output schema for frontend
    menuunits_out = [MenuUnitListItem.model_validate(m) for m in menuunits]
    total_pages = (total + limit - 1) // limit

    data = {
        "data": menuunits_out,
        "total": total,
        "pageno": page,
        "total_pages": total_pages,
        "error": ""
    }

    return APIResponse(
        status="success",
        msg="MenuUnits listed successfully",
        data=data,
    )




@router.get("/add/meta", summary="Get Add MenuUnit Form Metadata")
async def get_add_menuunit_meta(current_user=Depends(role_required(["admin"]))):
    meta = {
        "title": "Add Menu Unit",
        "submit_url": "/api/ui/menuunits/add",
        "submit_label": "Add",
        "method": "POST",
        "fields": [
            {
                "name": "label",
                "type": "text",
                "label": "Label",
                "required": True,
                "placeholder": "Display label (e.g. Users)"
            },
            {
                "name": "url",
                "type": "text",
                "label": "URL",
                "required": True,
                "placeholder": "/app/users"
            },
            {
                "name": "icon",
                "type": "text",
                "label": "Icon",
                "required": False,
                "placeholder": "Bootstrap Icon name (e.g. people)"
            },
            {
                "name": "type",
                "type": "select",
                "label": "Type",
                "required": True,
                "options": [
                    {"value": "link", "label": "Link"}
                ],
                "value": "link"  # default
            }
        ]
    }
    return APIResponse(status="success", msg="Fetched add menuunit form meta", data=meta)



@router.post("/add", summary="Add a new MenuUnit")
async def add_menuunit(
    req: MenuUnitCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    # Uniqueness check can be added if needed
    existing = db.query(MenuUnit).filter_by(url=req.url).first()
    if existing:
        return APIResponse(
            status="failed",
            msg="A Menu Unit with this URL already exists.",
            data=None
        )
    menuunit = MenuUnit(
        label=req.label,
        url=req.url,
        icon=req.icon,
        type=req.type,
    )
    db.add(menuunit)
    db.commit()
    db.refresh(menuunit)

    return APIResponse(
        status="success",
        msg="Menu unit added successfully",
        data=MenuUnitListItem.model_validate(menuunit)  # Return the new menu unit
    )




@router.get("/{id}/edit/meta")
def menu_unit_edit_meta(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"])) # use your auth dep, e.g. get_current_user_dep
):
    menuunit = db.query(MenuUnit).filter_by(id=id).first()
    if not menuunit:
        raise HTTPException(status_code=404, detail="Menu Unit not found")

    return APIResponse(
        status="success",
        msg="Edit form metadata",
        data={
            "title": "Edit Menu Unit",
            "submit_url": f"/api/ui/menuunits/{id}/edit",
            "submit_label": "Save Changes",
            "fields": MenuUnit.update_fields(menuunit),
        }
    )


@router.post("/{id}/edit")
def edit_menu_unit(
    id: int,
    req: MenuUnitUpdateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    menuunit = db.query(MenuUnit).filter_by(id=id).first()
    if not menuunit:
        raise HTTPException(status_code=404, detail="Menu Unit not found")

    # Example: allow updating these fields
    # Update allowed fields
    menuunit.label = req.label
    menuunit.url = req.url
    menuunit.icon = req.icon
    menuunit.type = req.type
    db.commit()
    return APIResponse(status="success", msg="User updated successfully", data=None)



@router.delete("/{id}/delete", summary="Delete MenuUnit")
def delete_menu_unit(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    menuunit = db.query(MenuUnit).filter_by(id=id).first()
    if not menuunit:
        raise HTTPException(status_code=404, detail="Menu Unit not found")
    
    db.delete(menuunit)
    db.commit()

    return APIResponse(status="success", msg="Menu unit deleted successfully", data=None)