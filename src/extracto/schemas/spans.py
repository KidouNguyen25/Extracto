"""Minimal shared contract for document-relative character spans.

Offsets use Python Unicode code-point indices into the *unchanged* source text.
This is a foundation, not a dataset-specific annotation converter.
"""

from dataclasses import dataclass


def validate_annotated_span(
    document_text: str, span_text: str, char_start: int, char_end: int
) -> None:
    """Raise ValueError when an annotated span does not match its source."""
    if not isinstance(document_text, str) or not isinstance(span_text, str):
        raise ValueError("Document and span text must be strings.")
    if type(char_start) is not int or type(char_end) is not int:
        raise ValueError("Character offsets must be integers.")
    if not (0 <= char_start < char_end <= len(document_text)):
        raise ValueError("Character offsets are outside the document or empty.")
    if document_text[char_start:char_end] != span_text:
        raise ValueError("Annotated span does not match original document text.")


@dataclass(frozen=True)
class AnnotatedSpan:
    """An annotation pointing into the original, immutable document text."""

    text: str
    char_start: int
    char_end: int

    def validate_against(self, document_text: str) -> None:
        validate_annotated_span(
            document_text, self.text, self.char_start, self.char_end
        )
