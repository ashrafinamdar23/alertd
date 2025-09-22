# app/routes/api/ui/menudropdown.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.ui.menudropdown import MenuDropdown
from app.schema.ui.menudropdown import MenuDropdownCreateRequest, MenuDropdownUpdateRequest
from app.utils.response import APIResponse
from app.security.roles import role_required
from app.models.ui.menuunit import MenuUnit

router = APIRouter(prefix="/menudropdowns")

@router.get("/list/meta", summary="Get MenuDropdown List Meta")
def get_menudropdown_list_meta(
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    # You may want to show available links as options
    menuunits = db.query(MenuUnit).filter_by(type="link").all()
    options = [
        {"value": m.id, "label": m.label, "icon": m.icon, "url": m.url}
        for m in menuunits
    ]
    return APIResponse(
        status="success",
        msg="Metadata fetched",
        data=MenuDropdown.list_meta(options)
    )



@router.get("/list", summary="List MenuDropdowns")
def list_menudropdowns(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    query = db.query(MenuDropdown)
    total = query.count()
    dropdowns = (
        query
        .order_by(MenuDropdown.id.asc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    # Collect all option_ids used by dropdowns in this page
    all_option_ids = set()
    for d in dropdowns:
        all_option_ids.update(d.option_ids or [])

    # Query all referenced MenuUnits at once (avoid N+1 queries)
    menuunits = db.query(MenuUnit).filter(MenuUnit.id.in_(all_option_ids)).all()
    menuunit_dict = {m.id: m for m in menuunits}

    # Format output
    data_out = []
    for d in dropdowns:
        options = []
        for oid in d.option_ids or []:
            mu = menuunit_dict.get(oid)
            if mu:
                options.append({
                    "id": mu.id,
                    "label": mu.label,
                    "icon": mu.icon,
                    "url": mu.url
                })
        data_out.append({
            "id": d.id,
            "label": d.label,
            "icon": d.icon,
            "url": d.url,
            "type": d.type,
            "options": options  # <-- main change
        })

    total_pages = (total + limit - 1) // limit

    data = {
        "data": data_out,
        "total": total,
        "pageno": page,
        "total_pages": total_pages,
        "error": ""
    }
    return APIResponse(
        status="success",
        msg="Dropdowns listed successfully",
        data=data
    )


@router.get("/add/meta", summary="Get Add MenuDropdown Form Metadata")
def get_add_menudropdown_meta(
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    menuunits = db.query(MenuUnit).filter_by(type="link").all()
    options = [
        {"value": m.id, "label": m.label, "icon": m.icon, "url": m.url}
        for m in menuunits
    ]
    fields = MenuDropdown.create_fields(options)
    meta = {
        "title": "Add Dropdown",
        "submit_url": "/api/ui/menudropdowns/add",
        "submit_label": "Add Dropdown",
        "fields": fields,
    }
    return APIResponse(status="success", msg="Fetched add menu dropdown form meta", data=meta)


@router.post("/add", summary="Add a new MenuDropdown")
def add_menu_dropdown(
    req: MenuDropdownCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    # Optional: Check label uniqueness, etc.

    dropdown = MenuDropdown(
        label=req.label,
        icon=req.icon,
        url=req.url or "#",
        option_ids=req.option_ids,
        type="dropdown"
    )
    db.add(dropdown)
    db.commit()
    db.refresh(dropdown)

    return APIResponse(
        status="success",
        msg="Dropdown added successfully",
        data={
            "id": dropdown.id,
            "label": dropdown.label
        }
    )



@router.get("/{id}/edit/meta", summary="Edit MenuDropdown Meta")
def menudropdown_edit_meta(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    dropdown = db.query(MenuDropdown).filter_by(id=id).first()
    if not dropdown:
        raise HTTPException(status_code=404, detail="Dropdown not found")

    # Get all menu units for multiselect options
    units = db.query(MenuUnit).all()
    menuunit_options = [
        {"value": u.id, "label": u.label, "icon": u.icon, "url": u.url}
        for u in units
    ]

    return APIResponse(
        status="success",
        msg="Edit Dropdown Meta",
        data={
            "title": "Edit Dropdown",
            "submit_url": f"/api/ui/menudropdowns/{id}/edit",
            "submit_label": "Save Changes",
            "fields": dropdown.update_fields(menuunit_options)
        }
    )



@router.post("/{id}/edit", summary="Edit MenuDropdown")
def menudropdown_edit(
    id: int,
    req: MenuDropdownUpdateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    dropdown = db.query(MenuDropdown).filter_by(id=id).first()
    if not dropdown:
        raise HTTPException(status_code=404, detail="Dropdown not found")
    dropdown.label = req.label
    dropdown.icon = req.icon
    dropdown.url = req.url
    dropdown.option_ids = req.option_ids
    db.commit()
    return APIResponse(status="success", msg="Dropdown updated successfully", data=None)



@router.delete("/{id}/delete", summary="Delete a MenuDropdown")
def delete_menudropdown(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    dropdown = db.query(MenuDropdown).filter_by(id=id).first()
    if not dropdown:
        raise HTTPException(status_code=404, detail="Dropdown not found")
    db.delete(dropdown)
    db.commit()
    return APIResponse(
        status="success",
        msg="Dropdown deleted successfully",
        data=None
    )