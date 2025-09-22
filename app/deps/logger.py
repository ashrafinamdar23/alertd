# app/deps/logger.py
from fastapi import Request
from typing import Annotated
def get_logger(request: Request):
    return request.app.state.logger
LoggerDep = Annotated[object, get_logger]  # or use logging.Logger if you prefer