"""Document number used by the Dueña and the Contador to log in."""

import re

DOCUMENT_PATTERN = re.compile(r"^[0-9]{5,12}$")


def normalize_document(document: str) -> str:
    """Strip spaces, dots and dashes people may type ("1.020.304.050")."""
    return re.sub(r"[\s.\-]", "", document)


def is_valid_document(document: str) -> bool:
    return bool(DOCUMENT_PATTERN.fullmatch(document))
