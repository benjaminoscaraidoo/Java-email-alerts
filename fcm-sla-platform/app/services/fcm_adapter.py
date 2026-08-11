import httpx

from app.core.config import get_settings
from app.schemas.integration import FcmAlertPayload


class FcmRestAdapter:
    """Adapter boundary for FCM REST APIs; map the remote payload in one place."""

    def fetch_open_alerts(self) -> list[FcmAlertPayload]:
        settings = get_settings()
        if not settings.fcm_api_url or not settings.fcm_api_token:
            raise RuntimeError("FCM_API_URL and FCM_API_TOKEN must be configured before pull synchronisation")
        headers = {"Authorization": f"Bearer {settings.fcm_api_token}"}
        with httpx.Client(timeout=settings.fcm_sync_timeout_seconds, headers=headers) as client:
            response = client.get(f"{settings.fcm_api_url.rstrip('/')}/alerts", params={"status": "OPEN"})
            response.raise_for_status()
        items = response.json().get("items", response.json())
        return [FcmAlertPayload.model_validate(item) for item in items]
