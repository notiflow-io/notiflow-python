import json
import threading
from typing import Any, Dict, Optional
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

from .result import Result

DEFAULT_BASE_URL = "https://api.notiflow.io"
DEFAULT_TIMEOUT = 5


class Notiflow:
    """
    Notiflow Python SDK client.

    This client NEVER raises exceptions. All errors are captured in the Result object.
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def event(
        self,
        event: str,
        data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
    ) -> Result:
        """
        Send an event to NotifyHub.

        This method NEVER raises exceptions. All errors are captured in the Result object.

        Args:
            event: The event name (e.g., "order.paid", "user.signup")
            data: Optional event data/context
            user_id: Optional user identifier

        Returns:
            Result object with success/failure status
        """
        return self._send(event, data or {}, user_id)

    def trigger(
        self,
        event: str,
        data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
    ) -> Result:
        """
        Trigger an event in Notiflow.

        This is the primary method for sending events. NEVER raises exceptions.
        All errors are captured in the Result object.

        Args:
            event: The event name (e.g., "order.paid", "user.signup")
            data: Event data/context available in templates as {{field}}
            user_id: Optional user identifier

        Returns:
            Result object with success/failure status
        """
        return self._send(event, data or {}, user_id)

    def track(
        self,
        event: str,
        data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
    ) -> Result:
        """Alias for trigger() - alternative naming."""
        return self.trigger(event, data, user_id)

    def trigger_async(
        self,
        event: str,
        data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
    ) -> None:
        """
        Trigger event and ignore the result (fire-and-forget).

        Useful when you don't care about the response.
        Errors are silently ignored.
        """

        def _send_in_background() -> None:
            try:
                self._send(event, data or {}, user_id)
            except Exception:
                pass  # Silently ignore all errors

        thread = threading.Thread(target=_send_in_background, daemon=True)
        thread.start()

    def event_async(
        self,
        event: str,
        data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
    ) -> None:
        """Alias for trigger_async()."""
        self.trigger_async(event, data, user_id)

    def _send(
        self,
        event: str,
        data: Dict[str, Any],
        user_id: Optional[str],
    ) -> Result:
        # Validate input
        if not event or not event.strip():
            return Result.fail("Event name is required")

        if len(event) > 255:
            return Result.fail("Event name must be 255 characters or less")

        if user_id is not None and len(user_id) > 255:
            return Result.fail("User ID must be 255 characters or less")

        # Build payload
        payload: Dict[str, Any] = {"event": event}

        if data:
            payload["data"] = data

        if user_id:
            payload["user_id"] = user_id

        try:
            request = Request(
                url=f"{self._base_url}/api/v1/events",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "User-Agent": "Notiflow-Python/1.0.0",
                },
                method="POST",
            )

            with urlopen(request, timeout=self._timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
                return Result.ok(
                    event_id=body.get("event_id"),
                    received_at=body.get("received_at"),
                )

        except HTTPError as e:
            try:
                body = json.loads(e.read().decode("utf-8"))
                error_message = body.get("message") or body.get("error") or f"HTTP {e.code}"
            except Exception:
                error_message = f"HTTP {e.code}"
            return Result.fail(error_message, e.code)

        except URLError as e:
            return Result.fail(f"Request failed: {e.reason}", 0)

        except TimeoutError:
            return Result.fail("Request timeout", 0)

        except Exception as e:
            # Catch ALL exceptions - never let them propagate
            return Result.fail(f"Request failed: {str(e)}", 0)
