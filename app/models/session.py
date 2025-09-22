# app/models/session.py
from sqlalchemy import Column, String, DateTime, Text
from app.db.base import Base
import datetime

class Session(Base):
    __tablename__ = "sessions"
    session_id = Column(String(128), primary_key=True)
    user_id = Column(String(64), nullable=False, index=True)
    data = Column(Text, nullable=True)
    expires_at = Column(DateTime, nullable=False, default=lambda: datetime.datetime.utcnow() + datetime.timedelta(days=7))

    @classmethod
    def flush_all(cls, db):
        db.query(cls).delete()
        db.commit()

    @classmethod
    def flush_user(cls, db, user_id):
        db.query(cls).filter(cls.user_id == user_id).delete()
        db.commit()

    @classmethod
    def cleanup_expired(cls, db):
        now = datetime.utcnow()
        db.query(cls).filter(cls.expires_at < now).delete()
        db.commit()