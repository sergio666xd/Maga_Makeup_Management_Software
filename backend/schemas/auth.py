from typing import Literal

from pydantic import BaseModel, field_validator
from pydantic_core import PydanticCustomError

from backend.security.document import is_valid_document, normalize_document

Role = Literal["duena", "contador"]


class LoginRequest(BaseModel):
    document: str
    password: str

    @field_validator("document")
    @classmethod
    def check_document(cls, value: str) -> str:
        document = normalize_document(value)
        if not is_valid_document(document):
            raise PydanticCustomError("document", "Escribe tu número de documento, solo números.")
        return document

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        if not value:
            raise PydanticCustomError("password", "Escribe tu clave.")
        return value


class CurrentUser(BaseModel):
    document: str
    name: str
    role: Role
