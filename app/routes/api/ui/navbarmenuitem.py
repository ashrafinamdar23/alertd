# app/routes/api/ui/navbarmenuitem.py

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.ui.navbarmenuitem import NavbarMenuItem
from app.models.ui.menuunit import MenuUnit
from app.models.ui.menudropdown import MenuDropdown
from app.schema.ui.navbar_menu_item import NavbarMenuItemCreateRequest
from app.utils.response import APIResponse
from app.security.roles import role_required

from sqlalchemy import or_

router = APIRouter(prefix="/navbarmenuitems")

@router.get("/list/meta", summary="Get NavbarMenuItem List Meta")
def get_navbarmenuitem_list_meta(
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    menuunit_options = [
        {"value": u.id, "label": u.label, "icon": u.icon, "url": u.url}
        for u in db.query(MenuUnit).all()
    ]
    menudropdown_options = [
        {"value": d.id, "label": d.label, "icon": d.icon, "url": d.url}
        for d in db.query(MenuDropdown).all()
    ]
    meta = NavbarMenuItem.list_meta(menuunit_options, menudropdown_options)
    return APIResponse(status="success", msg="Metadata fetched", data=meta)

@router.get("/list", summary="List Navbar Menu Items")
def list_navbar_menuitems(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    search: str = Query(None, description="Search text"),
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    # Start with base query
    query = db.query(NavbarMenuItem).order_by(NavbarMenuItem.sequence.asc())

    # Search logic (case-insensitive, includes menuunit/menudropdown labels)
    if search:
        search = search.strip()
        # Gather all menuunits/menudropdowns with matching label for richer search
        menuunits = db.query(MenuUnit).filter(MenuUnit.label.ilike(f"%{search}%")).all()
        menuunit_ids = [u.id for u in menuunits]
        menudropdowns = db.query(MenuDropdown).filter(MenuDropdown.label.ilike(f"%{search}%")).all()
        menudropdown_ids = [d.id for d in menudropdowns]

        query = query.filter(
            or_(
                NavbarMenuItem.role.ilike(f"%{search}%"),
                NavbarMenuItem.type.ilike(f"%{search}%"),
                NavbarMenuItem.menu_unit_id.in_(menuunit_ids) if menuunit_ids else False,
                NavbarMenuItem.menu_dropdown_id.in_(menudropdown_ids) if menudropdown_ids else False,
            )
        )

    total = query.count()
    menuitems = (
        query
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    # Pre-fetch for display (no filter here, as main filtering already done above)
    menuunits = {u.id: u for u in db.query(MenuUnit).all()}
    menudropdowns = {d.id: d for d in db.query(MenuDropdown).all()}

    data_out = []
    for item in menuitems:
        link = menuunits.get(item.menu_unit_id) if item.menu_unit_id else None
        dropdown = menudropdowns.get(item.menu_dropdown_id) if item.menu_dropdown_id else None

        data_out.append({
            "id": item.id,
            "role": item.role,
            "sequence": item.sequence,
            "type": item.type,
            "menuunit": {
                "id": link.id,
                "label": link.label,
                "icon": link.icon,
                "url": link.url,
            } if link else None,
            "menudropdown": {
                "id": dropdown.id,
                "label": dropdown.label,
                "icon": dropdown.icon,
                "url": dropdown.url,
            } if dropdown else None,
        })

    total_pages = (total + limit - 1) // limit

    data = {
        "data": data_out,
        "total": total,
        "pageno": page,
        "total_pages": total_pages,
        "error": "",
    }

    return APIResponse(
        status="success",
        msg="Navbar menu items listed successfully",
        data=data,
    )

@router.get("/add/meta", summary="Get Add NavbarMenuItem Form Metadata")
async def get_add_navbarmenuitem_meta(
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    menu_units = db.query(MenuUnit).all()
    dropdowns = db.query(MenuDropdown).all()
    return APIResponse(
        status="success",
        msg="Add Navbar Menu Item Meta",
        data=NavbarMenuItem.create_fields(menu_units, dropdowns)
    )

@router.post("/add", summary="Add Navbar Menu Item")
async def add_navbarmenuitem(
    req: NavbarMenuItemCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    # Validation for type/link/dropdown selection
    if req.type == "link":
        if not req.menu_unit_id:
            return APIResponse(status="failed", msg="Please select a Menu Link for type 'link'", data=None)
        if req.menu_dropdown_id:
            return APIResponse(status="failed", msg="Dropdown should be blank for type 'link'", data=None)
    elif req.type == "dropdown":
        if not req.menu_dropdown_id:
            return APIResponse(status="failed", msg="Please select a Dropdown for type 'dropdown'", data=None)
        if req.menu_unit_id:
            return APIResponse(status="failed", msg="Menu Link should be blank for type 'dropdown'", data=None)
    else:
        return APIResponse(status="failed", msg="Invalid type. Only 'link' or 'dropdown' allowed.", data=None)

    # Sequence uniqueness check per role
    existing = (
        db.query(NavbarMenuItem)
        .filter(NavbarMenuItem.role == req.role, NavbarMenuItem.sequence == req.sequence)
        .first()
    )
    if existing:
        return APIResponse(
            status="failed",
            msg=f"A menu item with sequence {req.sequence} already exists for role '{req.role}'.",
            data=None
        )

    navitem = NavbarMenuItem(
        sequence=req.sequence,
        type=req.type,
        role=req.role,
        menu_unit_id=req.menu_unit_id if req.type == "link" else None,
        menu_dropdown_id=req.menu_dropdown_id if req.type == "dropdown" else None,
    )
    db.add(navitem)
    db.commit()
    db.refresh(navitem)
    return APIResponse(status="success", msg="Navbar Menu Item added", data=None)

@router.get("/{id}/edit/meta", summary="Get Edit NavbarMenuItem Meta")
def navbar_menuitem_edit_meta(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    navitem = db.query(NavbarMenuItem).filter_by(id=id).first()
    if not navitem:
        return APIResponse(status="failed", msg="Menu item not found", data=None)

    menu_units = db.query(MenuUnit).all()
    dropdowns = db.query(MenuDropdown).all()
    fields = NavbarMenuItem.create_fields(menu_units, dropdowns)
    for field in fields:
        if field["name"] == "sequence":
            field["value"] = navitem.sequence
        elif field["name"] == "type":
            field["value"] = navitem.type
        elif field["name"] == "role":
            field["value"] = navitem.role
        elif field["name"] == "menu_unit_id":
            field["value"] = navitem.menu_unit_id
        elif field["name"] == "menu_dropdown_id":
            field["value"] = navitem.menu_dropdown_id

    meta = {
        "title": "Edit Navbar Menu Item",
        "submit_url": f"/api/ui/navbarmenuitems/{id}/edit",
        "submit_label": "Save Changes",
        "fields": fields,
    }
    return APIResponse(status="success", msg="Fetched edit form meta", data=meta)

@router.post("/{id}/edit", summary="Edit Navbar Menu Item")
async def edit_navbarmenuitem(
    id: int,
    req: NavbarMenuItemCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    navitem = db.query(NavbarMenuItem).filter_by(id=id).first()
    if not navitem:
        return APIResponse(status="failed", msg="Navbar menu item not found", data=None)

    # Validation for type/link/dropdown selection
    if req.type == "link":
        if not req.menu_unit_id:
            return APIResponse(status="failed", msg="Please select a Menu Link for type 'link'", data=None)
        if req.menu_dropdown_id:
            return APIResponse(status="failed", msg="Dropdown should be blank for type 'link'", data=None)
    elif req.type == "dropdown":
        if not req.menu_dropdown_id:
            return APIResponse(status="failed", msg="Please select a Dropdown for type 'dropdown'", data=None)
        if req.menu_unit_id:
            return APIResponse(status="failed", msg="Menu Link should be blank for type 'dropdown'", data=None)
    else:
        return APIResponse(status="failed", msg="Invalid type. Only 'link' or 'dropdown' allowed.", data=None)

    # Sequence uniqueness check per role (exclude self)
    exists = (
        db.query(NavbarMenuItem)
        .filter(
            NavbarMenuItem.sequence == req.sequence,
            NavbarMenuItem.role == req.role,
            NavbarMenuItem.id != id
        )
        .first()
    )
    if exists:
        return APIResponse(status="failed", msg="A menu item with this sequence already exists for this role.", data=None)

    navitem.sequence = req.sequence
    navitem.type = req.type
    navitem.role = req.role
    navitem.menu_unit_id = req.menu_unit_id if req.type == "link" else None
    navitem.menu_dropdown_id = req.menu_dropdown_id if req.type == "dropdown" else None

    db.commit()
    db.refresh(navitem)
    return APIResponse(status="success", msg="Navbar Menu Item updated", data=None)

# Optional: Delete endpoint (for completeness)
@router.delete("/{id}/delete", summary="Delete Navbar Menu Item")
async def delete_navbarmenuitem(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    navitem = db.query(NavbarMenuItem).filter_by(id=id).first()
    if not navitem:
        return APIResponse(status="failed", msg="Navbar menu item not found", data=None)
    db.delete(navitem)
    db.commit()
    return APIResponse(status="success", msg="Navbar Menu Item deleted", data=None)
