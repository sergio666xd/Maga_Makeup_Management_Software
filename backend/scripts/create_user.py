"""Create an account (Admin, Dueña or Contador), or change its password if it exists.

There's no public sign-up: accounts are created with this script, which writes straight
to the database (DATABASE_URL in .env.local, or production's if you export it).

    uv run python -m backend.scripts.create_user --document 1020304050 \\
        --name "Nombre Apellido" --role duena

The password is asked in the console so it doesn't end up in the shell history.
Changing it ends that person's open sessions and clears any lockout.
"""

import argparse
import getpass
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db import get_engine
from backend.modelos import User
from backend.security.document import is_valid_document, normalize_document
from backend.security.passwords import MIN_PASSWORD_LENGTH, hash_password


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--document", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--role", required=True, choices=["admin", "duena", "contador"])
    args = parser.parse_args()

    document = normalize_document(args.document)
    if not is_valid_document(document):
        sys.exit("El documento debe tener solo números, entre 5 y 12 dígitos.")
    password = getpass.getpass("Clave: ")
    if len(password) < MIN_PASSWORD_LENGTH:
        sys.exit(f"La clave debe tener al menos {MIN_PASSWORD_LENGTH} caracteres.")
    if getpass.getpass("Repite la clave: ") != password:
        sys.exit("Las claves no coinciden.")

    name = args.name.strip()
    with Session(get_engine()) as session:
        user = session.scalar(select(User).where(User.document == document))
        action = "Clave actualizada" if user else "Usuario creado"
        user = user or User(document=document)
        user.name = name
        user.role = args.role
        user.password_hash = hash_password(password)
        user.is_active = True
        user.failed_attempts = 0
        user.locked_until = None
        user.must_change_password = False
        session.add(user)
        session.commit()
    print(f"{action}: {name} ({args.role}) entra con el documento {document}.")


if __name__ == "__main__":
    main()
