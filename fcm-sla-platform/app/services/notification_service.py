from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.models.user import User


class NotificationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def notify_role(self, role: str, alert_id: str, title: str, message: str) -> int:
        users = self.db.scalars(select(User).where(User.role == role, User.is_active.is_(True))).all()
        for user in users:
            self.db.add(Notification(recipient_id=user.id, alert_id=alert_id, title=title, message=message))
        return len(users)

    def list_for_user(self, user_id: str) -> list[Notification]:
        return list(self.db.scalars(select(Notification).where(Notification.recipient_id == user_id).order_by(Notification.created_at.desc())))

    def mark_read(self, notification_id: str, user_id: str) -> Notification | None:
        notification = self.db.get(Notification, notification_id)
        if not notification or notification.recipient_id != user_id:
            return None
        notification.read = True
        self.db.commit()
        self.db.refresh(notification)
        return notification
