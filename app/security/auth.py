# app/security/auth.py
from datetime import datetime, timedelta
from typing import Optional
from jose import ExpiredSignatureError, jwt, JWTError
from passlib.context import CryptContext
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from fastapi import Request, Depends
from fastapi.security import HTTPBearer, OAuth2PasswordBearer


import app
from app.models.user import User
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
bearer_scheme = HTTPBearer()





pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def get_user(db: Session, username: str) -> Optional[User]:
    # Assumes username is the email
    return db.query(User).filter(User.email == username, User.is_active == True).first()

def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    user = get_user(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

def create_access_token(
    data: dict,
    secret_key: str,
    algorithm: str,
    expires_minutes: int
) -> str:
    """
    Create a JWT token containing all provided data and an expiration time.

    Args:
        data: Dictionary with user info (e.g., {"sub": user.email, "role": user.role, ...})
        secret_key: JWT signing key
        algorithm: JWT algorithm, e.g. "HS256"
        expires_minutes: Minutes until token expires

    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=expires_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, secret_key, algorithm=algorithm)

def decode_access_token(token: str, secret_key: str, algorithm: str) -> Optional[dict]:
    """
    Decodes a JWT and returns its payload if valid.
    Returns None if token is invalid or expired.
    """
    try:
        payload = jwt.decode(token, secret_key, algorithms=[algorithm])
        return payload
    except ExpiredSignatureError:
        # Optionally: log or handle expired token differently
        return None
    except JWTError:
        return None

def get_current_user(token: str, db: Session, secret_key: str, algorithm: str) -> Optional[User]:
    payload = decode_access_token(token, secret_key, algorithm)
    
    if payload is None or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    username = payload["sub"]
    user = get_user(db, username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_current_user_dep1(request: Request, credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    db = request.app.state.db_sessionmaker()
    jwt_config = request.app.state.config.jwt
    try:
        token = credentials.credentials
        user = get_current_user_from_jwt(
            token, jwt_config.secret_key, jwt_config.algorithm
        )
        return user
    finally:
        db.close()


def get_current_user_dep(request: Request, credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    db = request.app.state.db_sessionmaker()
    jwt_config = request.app.state.config.jwt
    try:
        token = credentials.credentials
        # Decode token and get username (email)
        payload = decode_access_token(token, jwt_config.secret_key, jwt_config.algorithm)
        if payload is None or "sub" not in payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        username = payload["sub"]
        # Query DB for user model
        user = db.query(User).filter(User.email == username, User.is_active == True).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user
    finally:
        db.close()


def get_current_user_from_jwt(token: str, secret_key: str, algorithm: str) -> dict:
    payload = decode_access_token(token, secret_key, algorithm)
    if payload is None or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload  # This dict now has user info as included above