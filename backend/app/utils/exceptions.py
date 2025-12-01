"""Custom exceptions."""


class OCRProcessingError(Exception):
    """OCR processing error."""

    pass


class LLMExtractionError(Exception):
    """LLM extraction error."""

    pass


class ValidationError(Exception):
    """Validation error."""

    pass


class StorageError(Exception):
    """Storage error."""

    pass

