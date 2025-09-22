# app/main.py

import asyncio
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from app.db import init_db
from app.middleware.auth import SessionAuthMiddleware
from app.state import create_state
from app.routes import register_api_routes
from app.logger import setup_logging
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import SQLAlchemyError
from app.workers.consumer import consume_alert_queue
from app.workers.scheduler import cancel_all_tasks, register_task, start_scheduler, stop_scheduler
from app.middleware.errors import ExceptionLoggingMiddleware
#from app.workers.consumer import  cancel_all_running_tasks


from app.utils.response import APIResponse

from app.middleware.timing import RequestTimingMiddleware


def create_app(config: dict) -> FastAPI:
    app = FastAPI(title="CeventOps")
    # Add this for development!
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # React dev server
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(ExceptionLoggingMiddleware)

    # Initialize database
    db = init_db(config.database)

    if config.logging["level"] == "DEBUG":
        app.debug = True 


    logger = setup_logging(config)

    # Create app state (config, db, templates)
    app.state = create_state(config=config, db=db, logger=logger)
    app.state.logger.info("Application is starting")

    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    app.add_middleware(RequestTimingMiddleware)

    # Register API/UI routes (stubbed for now)
    register_api_routes(app)

    @app.exception_handler(StarletteHTTPException)
    async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
        # If exc.detail is already a dict (our APIResponse), return it directly
        if isinstance(exc.detail, dict) and "status" in exc.detail:
            content = exc.detail
        else:
            content = APIResponse(
                status="failed",
                msg=str(exc.detail),
                data=None
            ).dict()    

        return JSONResponse(
            status_code=exc.status_code,
            content=content
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content=APIResponse(
                status="failed",
                msg="Validation error",
                data=exc.errors()
            ).dict()
        )

    @app.exception_handler(SQLAlchemyError)
    async def db_exception_handler(request: Request, exc: SQLAlchemyError):
        return JSONResponse(
            status_code=500,
            content=APIResponse(
                status="failed",
                msg="Database error",
                data=str(exc)
            ).dict()
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        # You can also log exc here for debugging
        return JSONResponse(
            status_code=500,
            content=APIResponse(
                status="failed",
                msg="Internal server error",
                data=str(exc)
            ).dict()
        )
 

    @app.on_event("startup")
    async def startup():
        print("🚀 CeventOps is starting...")
        start_scheduler(app)
        task = asyncio.create_task(consume_alert_queue(app))
        register_task(task)

    @app.on_event("shutdown")
    async def shutdown():
        print("🛑 CeventOps is shutting down...")
        stop_scheduler()
        await cancel_all_tasks()
        #await cancel_all_running_tasks()
    


    return app
