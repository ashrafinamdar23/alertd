from fastapi import Request
from sqlalchemy.orm import Session

def get_db(request: Request):
    db = request.app.state.db_sessionmaker()
    try:
        yield db
    finally:
        db.close()
