# app/routes/__init__.py

from fastapi import FastAPI
from app.routes.api import base, ui_navbar
from app.routes.api.auth import auth
from app.routes.api.auth import users
from app.routes.api.ui import menuunit, menudropdown, navbarmenuitem
from app.routes.api.catchtower import customer, cluster, alert
from app.routes.api.meta import timezones as meta_timezones




def register_api_routes(app: FastAPI):
    app.include_router(base.router, prefix="/api", tags=["Base"])
    app.include_router(ui_navbar.router, prefix="/api", tags=["UI"])
    app.include_router(auth.router,prefix="/api/auth", tags=["Auth"])
    app.include_router(users.router,prefix="/api", tags=["Users"])
    app.include_router(menuunit.router,prefix="/api/ui", tags=["Menu"])
    app.include_router(menudropdown.router,prefix="/api/ui", tags=["Menu"])
    app.include_router(navbarmenuitem.router,prefix="/api/ui", tags=["Menu"])
    app.include_router(customer.router,prefix="/api/catchtower", tags=["Catchtower"])
    app.include_router(cluster.router,prefix="/api/catchtower", tags=["Catchtower"])
    app.include_router(alert.router,prefix="/api/catchtower", tags=["Catchtower"])
    app.include_router(meta_timezones.router, prefix="/api", tags=["Meta"])



    app.state.logger.info("API Route registration completed")
    # Add more routes as you build them
    # app.include_router(alerts.router)
    # app.include_router(users.router)


