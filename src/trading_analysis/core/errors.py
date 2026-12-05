"""Application errors with stable CLI exit codes."""

from typing import ClassVar


class TradingAnalysisError(Exception):
    """Base application error. Supply only diagnostics safe to print."""

    code: ClassVar[str] = "TRADING_ANALYSIS_ERROR"
    exit_code: ClassVar[int] = 1


class ConfigurationError(TradingAnalysisError):
    """Reject invalid configuration with a diagnostic that omits input values."""

    code: ClassVar[str] = "INVALID_CONFIGURATION"
    exit_code: ClassVar[int] = 2


class UnauthorizedError(TradingAnalysisError):
    """Reject an operation with a stable rights reason code."""

    code: ClassVar[str] = "UNAUTHORIZED"
    exit_code: ClassVar[int] = 3


class UnavailableError(TradingAnalysisError):
    """Report an unavailable resource with a safe diagnostic."""

    code: ClassVar[str] = "UNAVAILABLE"
    exit_code: ClassVar[int] = 4
