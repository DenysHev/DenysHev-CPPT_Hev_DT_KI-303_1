"""Domain errors raised while reading and validating inventory data."""


class DataError(ValueError):
    """Invalid or inaccessible inventory data, optionally tied to a CSV row."""

    def __init__(self, message: str, row_number: int | None = None) -> None:
        self.row_number = row_number
        if row_number is not None:
            message = f"рядок {row_number}: {message}"
        super().__init__(message)
