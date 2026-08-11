from fastapi import APIRouter

from app.api import alerts, auth, dashboard, health, integrations, notifications, sla, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(alerts.router)
api_router.include_router(sla.router)
api_router.include_router(dashboard.router)
api_router.include_router(integrations.router)
api_router.include_router(notifications.router)
api_router.include_router(health.router)
