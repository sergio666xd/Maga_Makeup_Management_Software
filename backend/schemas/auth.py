from typing import Literal

from pydantic import BaseModel, field_validator
from pydantic_core import PydanticCustomError

from backend.security.document import is_valid_document, normalize_document
from backend.security.passwords import MIN_PASSWORD_LENGTH

Role = Literal["admin", "duena", "contador"]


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


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

    @field_validator("current_password")
    @classmethod
    def check_current_password(cls, value: str) -> str:
        if not value:
            raise PydanticCustomError("current_password", "Escribe tu clave actual.")
        return value

    @field_validator("new_password")
    @classmethod
    def check_new_password(cls, value: str) -> str:
        if len(value) < MIN_PASSWORD_LENGTH:
            raise PydanticCustomError(
                "new_password",
                "La clave nueva debe tener al menos {min} caracteres.",
                {"min": MIN_PASSWORD_LENGTH},
            )
        return value


class CurrentUser(BaseModel):
    document: str
    name: str
    role: Role
    must_change_password: bool = False
