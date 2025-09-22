from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.security import hash_password
from app.db.session import get_db
from app.models.user import User
from app.security.roles import role_required
from app.schema.user.user import ResetPasswordRequest, UserListItem, UserUpdateRequest
from app.utils.response import APIResponse
from app.security import auth
from app.schema.user.user import UserCreateRequest

router = APIRouter()


@router.delete("/users/{user_id}/delete")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    user = db.query(User).filter_by(id=user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.email.lower() == "mscoe@optiva.com":
        return APIResponse(
            status="failed",
            msg="Cannot delete system user.",
            data=None
        )
    db.delete(user)
    db.commit()
    return APIResponse(status="success", msg="User deleted successfully", data=None)


@router.get("/users/{user_id}/edit/meta")
def user_edit_meta(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"])) # use your auth dep, e.g. get_current_user_dep
):
    user = db.query(User).filter_by(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return APIResponse(
        status="success",
        msg="Edit form metadata",
        data={
            "title": "Edit User",
            "submit_url": f"/api/users/{user_id}/edit",
            "submit_label": "Save Changes",
            "fields": User.update_fields(user),
        }
    )


@router.get("/users/{user_id}/reset_password/meta")
def user_reset_password_meta(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"])) # use your auth dep, e.g. get_current_user_dep
):
    user = db.query(User).filter_by(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return APIResponse(
        status="success",
        msg="Reset Password Meta",
        data={
            "title": "Reset Password",
            "submit_url": f"/api/users/{user_id}/reset_password",
            "submit_label": "Reset",
            "fields": User.reset_password_fields(user),
        }
    )

@router.post("/users/{user_id}/reset_password")
def reset_password(
    user_id: int,
    req: ResetPasswordRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    user = db.query(User).filter_by(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Example: allow updating these fields
    user.hashed_password =  hash_password(req.password)
    db.commit()

    return APIResponse(status="success", msg=f"User {user.full_name} password reseted successfully", data=None)



@router.post("/users/{user_id}/edit")
def edit_user(
    user_id: int,
    req: UserUpdateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))
):
    user = db.query(User).filter_by(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Example: allow updating these fields
    user.full_name = req.full_name
    user.role = req.role
    user.is_active = req.is_active
    db.commit()

    return APIResponse(status="success", msg="User updated successfully", data=None)

@router.get("/users/list/meta",  summary="Get User List Meta", response_model=APIResponse)
async def get_user_list_meta(current_user=Depends(auth.get_current_user_dep)):
    return APIResponse(status="success", msg="Metadata fetched", data=User.list_meta())

@router.get("/users/add/meta",  summary="Get Add User Form Metadata")
async def get_add_user_meta(current_user=Depends(auth.get_current_user_dep)):
    meta = {
        "title": "Add User",
        "submit_url": "/api/users/add",
        "submit_label": "Add User",
        "method": "POST",
        "fields": User.create_fields(),
    }
    return APIResponse(status="success", msg="Fetched add user form meta", data=meta)


@router.post("/users/add",  summary="Add a new user")
async def add_user(
    req: UserCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(role_required(["admin"]))  # Only admin allowed!
):
    # Uniqueness check
    if db.query(User).filter_by(email=req.email).first():
        return APIResponse(status="failed", msg="Email already exists", data=None)

    hashed_pw = hash_password(req.password)

    user = User(
        email=req.email,
        full_name=req.full_name,
        role=req.role,
        hashed_password=hashed_pw,
        is_active=req.is_active,
    )
    db.add(user)
    db.commit()
    db.refresh(user)  # To get auto fields like id, created_at

    return APIResponse(
        status="success",
        msg="User added successfully",
        data=UserListItem.model_validate(user)  # Return the new user, or data=None if you prefer
    )


@router.get("/users",  summary="List Users", response_model=APIResponse)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    role: str = Query(None, description="Filter by role"),
    is_active: bool = Query(None, description="Filter by active status"),
    db: Session = Depends(get_db),
    current_user=Depends(auth.get_current_user_dep),
):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    total = query.count()
    users = (
        query
        .order_by(User.id.asc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    # Convert to dicts for frontend
    users_out = [UserListItem.model_validate(u) for u in users]
    total_pages = (total + limit - 1) // limit

    data = {
        "data": users_out,
        "total": total,
        "pageno": page,
        "total_pages": total_pages,
        "error": ""

    }

    return APIResponse(
        status="success",
        msg="Users listed successfully",
        data=data,
    )