from fastapi import APIRouter, Depends, Request, HTTPException, status, Form, Header
import app
from app.core.security import verify_password
from app.schema.auth.auth import ChangePasswordRequest
from app.security import auth
from fastapi.security import OAuth2PasswordBearer
from time import time
from app.utils.response import APIResponse
from app.models.user import User
from sqlalchemy.orm import Session
from app.db.session import get_db
router = APIRouter()



@router.post("/login", response_model=APIResponse)
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    logger = request.app.state.logger
    t0 = time()
    logger.debug("Login handler: start")

    db = request.app.state.db_sessionmaker()
    t1 = time()
    logger.debug(f"Login handler: got DB session ({(t1 - t0)*1000:.2f}ms)")

    jwt_config = request.app.state.config.jwt

    # Step 1: Authenticate user (DB + bcrypt)
    t2 = time()
    user = auth.authenticate_user(db, username, password)
    t3 = time()
    logger.debug(f"Login handler: user authentication ({(t3 - t2)*1000:.2f}ms)")

    if not user:
        db.close()
        t4 = time()
        logger.debug(f"Login handler: authentication failed, total time ({(t4 - t0)*1000:.2f}ms)")
        return APIResponse(
            status="failed",
            msg="Incorrect username or password",
            data=None
        )

    # Step 2: Create access token
    t4 = time()
    access_token = auth.create_access_token(
        data={
            "sub": user.email,
            "id": user.id,
            "role": user.role,
            "full_name": user.full_name,
            "is_active": user.is_active
        },
        secret_key=jwt_config.secret_key,
        algorithm=jwt_config.algorithm,
        expires_minutes=jwt_config.access_token_expire_minutes
    )
    t5 = time()
    logger.debug(f"Login handler: JWT creation ({(t5 - t4)*1000:.2f}ms)")

    db.close()
    t6 = time()
    logger.debug(f"Login handler: finished, total time ({(t6 - t0)*1000:.2f}ms)")

    return APIResponse(
        status="success",
        msg="Login successful",
        data={
            "access_token": access_token,
            "token_type": "bearer"
        }
    )



@router.get("/me")
async def read_users_me(current_user=Depends(auth.get_current_user_dep)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "is_active": current_user.is_active,
    }



@router.get("/change-password/meta", tags=["User"], summary="Get Change Password Form Metadata", response_model=APIResponse)
async def get_change_password_form(current_user=Depends(auth.get_current_user_dep)):
    form_metadata = {
        "title": "Change Password",
        "submit_url": "/api/auth/change-password",
        "submit_label": "Change Password",
        "method": "POST",
        "fields": User.change_password_fields(),
    }

    return APIResponse(status="success", msg="Form metadata fetched successfully", data=form_metadata)



@router.post("/change-password", response_model=APIResponse, tags=["Auth"])
async def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(auth.get_current_user_dep),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=400,
            detail=APIResponse(status="failed", msg="Current password is incorrect").dict()
        )


    if payload.new_password != payload.confirm_password:
        raise HTTPException(
            status_code=400,
            detail=APIResponse(status="failed", msg="New passwords do not match").dict()
        )


    # Optional: Add password strength validation here

    current_user.hashed_password = auth.get_password_hash(payload.new_password)
    try:
        db.add(current_user)
        db.commit()
        db.refresh(current_user)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=APIResponse(status="failed", msg="Internal server error during password update").dict()
        )

    return APIResponse(
        status="success",
        msg="Password changed successfully",
        data=None
    )