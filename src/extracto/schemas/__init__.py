"""Shared annotation contracts. Data-specific formats are defined by M3."""

from .spans import AnnotatedSpan, validate_annotated_span

__all__ = ["AnnotatedSpan", "validate_annotated_span"]
