"""Application errors with stable CLI exit codes."""

from typing import ClassVar

AUDIT_PATH_NOT_PRIVATE_HINT = (
    "make the audit directories owner-only (chmod 700) and the audit log owner-only (chmod 600), "
    "then retry"
)


class TradingAnalysisError(Exception):
    """Base application error. Supply only diagnostics safe to print."""

    code: ClassVar[str] = "TRADING_ANALYSIS_ERROR"
    exit_code: ClassVar[int] = 1
    hint: ClassVar[str | None] = None


class ConfigurationError(TradingAnalysisError):
    """Reject invalid configuration with a diagnostic that omits input values."""

    code: ClassVar[str] = "INVALID_CONFIGURATION"
    exit_code: ClassVar[int] = 2


class InvalidInputError(TradingAnalysisError):
    """Reject invalid input with a diagnostic that omits input values."""

    code: ClassVar[str] = "INVALID_INPUT"
    exit_code: ClassVar[int] = 2


class UnauthorizedError(TradingAnalysisError):
    """Reject an operation with a stable rights reason code."""

    code: ClassVar[str] = "UNAUTHORIZED"
    exit_code: ClassVar[int] = 3


class UnavailableError(TradingAnalysisError):
    """Report an unavailable resource with a safe diagnostic."""

    code: ClassVar[str] = "UNAVAILABLE"
    exit_code: ClassVar[int] = 4


class AuditUnavailableError(UnavailableError):
    """A required rights decision could not be recorded."""

    code: ClassVar[str] = "AUDIT_UNAVAILABLE"

    def __init__(self, message: str = "rights audit log unavailable") -> None:
        super().__init__(message)


class AuditPathNotPrivateError(AuditUnavailableError):
    """An otherwise valid audit path grants access to group or other users."""

    hint = AUDIT_PATH_NOT_PRIVATE_HINT


class SchemaNotReadyError(UnavailableError):
    """The configured database is not at the current migration head."""

    code: ClassVar[str] = "SCHEMA_NOT_READY"

    def __init__(self) -> None:
        super().__init__("Run trading-analysis db migrate before importing data")


class PublicationPausedError(UnavailableError):
    """The clock is earlier than a receipt import or an existing marker."""

    code: ClassVar[str] = "PUBLICATION_PAUSED"

    def __init__(self) -> None:
        super().__init__("Publication paused. Correct the clock and retry.")


class InvalidAdministrativeRequestError(InvalidInputError):
    """The request lacks a single, consistently named authorization reference."""

    rule = "INVALID_ADMINISTRATIVE_REQUEST"

    def __init__(self) -> None:
        super().__init__("An administrative request requires one matching authorization reference")


class AuthorizationReusedError(InvalidInputError):
    """A different request already used the administrative authorization."""

    rule = "AUTHORIZATION_REUSED"

    def __init__(self) -> None:
        super().__init__("The administrative authorization reference has already been used")


class StalePreviewError(InvalidInputError):
    """A distinct request was prepared against an earlier series generation."""

    rule = "STALE_PREVIEW"

    def __init__(self) -> None:
        super().__init__("The series generation has changed since preview")


class UnknownCorrectionError(InvalidInputError):
    """A requested correction has no eligible source row."""

    rule = "UNKNOWN_CORRECTION"

    def __init__(self) -> None:
        super().__init__("A correction does not match an accepted source session")
