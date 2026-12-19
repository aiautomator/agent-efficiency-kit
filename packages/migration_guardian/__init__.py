"""Local, read-only SQL migration risk scanner."""
from .scanner import scan_sql

__all__ = ["scan_sql"]
__version__ = "0.1.0"
