from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_500_INTERNAL_SERVER_ERROR
from app.db.session import get_db
from app.models.session import Session
from app.utils.navbar import build_navbar_for_role
from app.security.auth import decode_access_token
from app.utils.response import APIResponse

router = APIRouter()

@router.get("/ui/navbar", tags=["UI"], summary="UI Navbar/Menu structure")
def get_navbar(request: Request, db: Session = Depends(get_db)):
    logger = request.app.state.logger
    try:
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.lower().startswith("bearer "):
            role = "viewer"
        else:
            token = auth_header.split(" ", 1)[1]
            config = request.app.state.config.jwt
            payload = decode_access_token(token, config.secret_key, config.algorithm)
            if not payload or "role" not in payload:
                return JSONResponse(
                    status_code=HTTP_401_UNAUTHORIZED,
                    content=APIResponse(
                        status="failed",
                        msg="Invalid authentication credentials",
                        data=None
                    ).dict()
                )
            role = payload["role"]

        navbar = build_navbar_for_role(role=role, db=db, logger=logger)

        return APIResponse(
            status="success",
            msg="Navbar fetched successfully",
            data=navbar
        )

    except Exception as e:
        logger.exception("Error fetching navbar")
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content=APIResponse(
                status="failed",
                msg=f"Failed to fetch navbar: {str(e)}",
                data=None
            ).dict()
        )


@router.get("/ui/navbar1", tags=["UI"], summary="UI Navbar/Menu structure")
def get_navbar1(request: Request):
    logger = request.app.state.logger
    try:
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.lower().startswith("bearer "):
            role = "viewer"
        else:
            token = auth_header.split(" ", 1)[1]
            config = request.app.state.config.jwt
            payload = decode_access_token(token, config.secret_key, config.algorithm)
            if not payload or "role" not in payload:
                return JSONResponse(
                    status_code=HTTP_401_UNAUTHORIZED,
                    content=APIResponse(status="failed", msg="Invalid authentication credentials", data=None).dict()
                )
            role = payload["role"]

        navbar = build_navbar_for_role(role)

        return APIResponse(status="success", msg="Navbar fetched successfully", data=navbar)

    except Exception as e:
        # Log the exception here if you have logging
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content=APIResponse(status="failed", msg=f"Failed to fetch navbar: {str(e)}", data=None).dict()
        )
