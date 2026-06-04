"""Domain-specific exceptions."""


class OpendataMcpError(Exception):
    """Base exception for expected jp-local-opendata-mcp failures."""


class PortalConfigError(OpendataMcpError):
    """Raised when a portal configuration file is invalid."""


class PortalNotFoundError(OpendataMcpError):
    """Raised when a requested portal id is not configured."""


class AdapterError(OpendataMcpError):
    """Raised when a remote portal API call fails."""


class SafetyError(OpendataMcpError):
    """Raised when a URL, size, or data operation violates safety rules."""


class UnsupportedResourceError(OpendataMcpError):
    """Raised when a resource format cannot be previewed safely."""
