from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Result:
    """Immutable result object representing success or failure."""

    success: bool
    event_id: Optional[str]
    received_at: Optional[str]
    error: Optional[str]
    error_code: int

    @classmethod
    def ok(
        cls,
        event_id: Optional[str] = None,
        received_at: Optional[str] = None,
    ) -> "Result":
        return cls(
            success=True,
            event_id=event_id,
            received_at=received_at,
            error=None,
            error_code=0,
        )

    @classmethod
    def fail(cls, message: str, code: int = 0) -> "Result":
        return cls(
            success=False,
            event_id=None,
            received_at=None,
            error=message,
            error_code=code,
        )

    def is_success(self) -> bool:
        return self.success

    def is_failure(self) -> bool:
        return not self.success
