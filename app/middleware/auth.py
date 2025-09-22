import datetime
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.types import ASGIApp
from sqlalchemy.orm import Session as DBSession
from app.models.session import Session as UserSession
from app.models.user import User

class SessionAuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        # Default: not logged in
        request.state.user = None

        session_id = request.cookies.get("ceventops_session")
        if session_id:
            db_sessionmaker = getattr(request.app.state, "db_sessionmaker", None)
            if db_sessionmaker:
                db = db_sessionmaker()
                try:
                    session = db.query(UserSession).filter_by(session_id=session_id).first()
                    now = datetime.datetime.utcnow()
                    if session and session.expires_at > now:
                        user = db.query(User).filter_by(id=session.user_id).first()
                        if user and user.is_active:
                            request.state.user = user
                finally:
                    db.close()

        response = await call_next(request)
        return response
