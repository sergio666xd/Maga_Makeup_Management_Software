"""Punto de entrada para Vercel: expone la app de FastAPI de backend.main.

vercel.json envía /api/* a esta función; FastAPI recibe la ruta original.
"""

import sys
from pathlib import Path

# En Vercel la función corre desde la raíz del proyecto, pero lo aseguramos
# para que `import backend` funcione también si cambia el directorio de trabajo.
RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from backend.main import app  # noqa: E402

__all__ = ["app"]
