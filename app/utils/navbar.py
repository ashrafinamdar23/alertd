# app/utils/navbar.py

from sqlalchemy.orm import Session
from app.models.ui.navbarmenuitem import NavbarMenuItem
from app.models.ui.menuunit import MenuUnit
from app.models.ui.menudropdown import MenuDropdown
from logging import Logger


def allowed_roles_for(role: str) -> list[str]:
    if role == "admin":
        return ["viewer", "user", "admin"]
    elif role == "user":
        return ["viewer", "user"]
    return ["viewer"]


def build_navbar_for_role(role: str = "viewer", db: Session = None, logger = None) -> dict:
    app_title = "CoE Event Ops"
    base_menu = [{"type": "link", "value": "Home", "url": "/app", "icon": "house-door"}]

    if not db:
        return {"app_title": app_title, "menu": base_menu}

    allowed_roles = allowed_roles_for(role)

    menu: list[dict] = []

    # Cache menu units by ID for quick lookup
    menu_unit_map = {
        mu.id: mu
        for mu in db.query(MenuUnit).all()
    }

    # Fetch dropdowns and convert to usable map
    dropdown_map = {
        dd.id: dd
        for dd in db.query(MenuDropdown).all()
    }

    # Fetch relevant NavbarMenuItems for the allowed roles
    items = (
        db.query(NavbarMenuItem)
        .filter(NavbarMenuItem.role.in_(allowed_roles))
        .order_by(NavbarMenuItem.sequence)
        .all()
    )

    for item in items:
        if item.type == "link" and item.menu_unit_id in menu_unit_map:
            unit = menu_unit_map[item.menu_unit_id]
            menu.append({
                "type": "link",
                "value": unit.label,
                "url": unit.url,
                **({"icon": unit.icon} if unit.icon else {})
            })

        elif item.type == "dropdown" and item.menu_dropdown_id in dropdown_map:
            dropdown = dropdown_map[item.menu_dropdown_id]
            children = []

            for unit_id in dropdown.option_ids:
                unit = menu_unit_map.get(unit_id)
                if unit:
                    children.append({
                        "type": "link",
                        "value": unit.label,
                        "url": unit.url,
                        **({"icon": unit.icon} if unit.icon else {})
                    })

            if children:
                menu.append({
                    "type": "dropdown",
                    "value": dropdown.label,
                    "url": dropdown.url or "#",
                    **({"icon": dropdown.icon} if dropdown.icon else {}),
                    "options": children
                })

    return {
        "app_title": app_title,
        "menu": base_menu + menu
    }

def build_navbar_for_role1(role: str = "viewer") -> dict:
    app_title = "CoE Event Ops"
    base_menu = [
        {"type": "link", "value": "Home", "url": "/app"},
    ]
    admin_menu = [
            {
                "type": "dropdown",
                "value": "Administration",
                "url": "#",
                "options": [
                    {"type": "link", "value": "Users","icon": "people", "url": "/app/users"},
                    {"type": "link", "value": "Menu Units", "url": "/app/ui/menuunits", "icon": "list"},
                    { "type": "link", "value": "Menu Dropdowns", "url": "/app/ui/menudropdowns", "icon": "list-ul" },
                    { "type": "link", "value": "Navigation Bar", "url": "/app/ui/navbarmenuitems", "icon": "menu-button-wide-fill" },
                    {"type": "link", "value": "Configure Items", "url": "#", "options": []},
                ],
            }
        ]
    
    user_menu = [
            {
                "type": "dropdown",
                "value": "Config",
                "url": "#",
                "options": [
                    {"type": "link", "value": "Configure Items", "url": "#", "options": []},
                ],
            }
        ]




    if role == "admin":
        menu = base_menu + user_menu + admin_menu
    elif role == "user":
        menu = base_menu + user_menu
    else:  # viewer or unknown
        menu = base_menu

    return {
        "app_title": app_title,
        "menu": menu,
    }
