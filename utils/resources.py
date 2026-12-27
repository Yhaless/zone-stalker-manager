import sys
from pathlib import Path


def resource_path(rel: str) -> Path:
    """
    Resolve caminho de recursos (ícones, etc.) funcionando em dev e no .exe.
    No .exe, o PyInstaller coloca os arquivos em sys._MEIPASS.
    """
    base = getattr(sys, "_MEIPASS", None)
    if base is not None:
        return Path(base) / rel
    return Path(__file__).resolve().parent.parent / rel
