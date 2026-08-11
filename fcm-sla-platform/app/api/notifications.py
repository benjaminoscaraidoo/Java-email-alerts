from fastapi import APIRouter, HTTPException

from app.core.dependencies import CurrentUser, DbSession
from app.schemas.notification import NotificationResponse
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/api/v1/notifications", tags=["Notifications"])


@router.get("/", response_model=list[NotificationResponse])
def list_notifications(db: DbSession, current_user: CurrentUser):
    return NotificationService(db).list_for_user(current_user.id)


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_notification_read(notification_id: str, db: DbSession, current_user: CurrentUser):
    notification = NotificationService(db).mark_read(notification_id, current_user.id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notification
