from contextlib import contextmanager
from pathlib import Path
import os
import sqlite3
import sys

# Configuração de caminho (permite override em testes)
_DB_PATH_OVERRIDE: Path | None = None


def set_db_path(path):
    """Define um caminho alternativo para o banco (usado nos testes)."""
    global _DB_PATH_OVERRIDE
    _DB_PATH_OVERRIDE = Path(path) if path else None


def get_db_path() -> Path:
    if _DB_PATH_OVERRIDE is not None:
        return _DB_PATH_OVERRIDE

    if getattr(sys, "frozen", False):
        # Executando como .exe gerado pelo PyInstaller:
        # grava em %APPDATA%\ZoneStalker\data\
        base = Path(os.environ.get("APPDATA", Path.home())) / "ZoneStalker"
    else:
        # Executando como .py: grava ao lado do projeto
        base = Path(__file__).resolve().parent

    return base / "data" / "zone_stalker.db"

# Carga inicial (apenas na primeira criação do banco)
INITIAL_ITEMS: list[tuple[str, int | None]] = [
    ("5.56x45mm M855", 1365),
    ("7.62x25mm FMJ", 955),
    ("9x18mm FMJ", 259),
    ("9x19mm FMJ", 511),
    ("AI-2 Kit médico", 17),
    ("AI-2 Kit médico científico", 3412),
    ("AI-2 Kit médico militar", 1706),
    ("Agua filtrada", 163),
    ("Alicate de bico pontudo", 341),
    ("Alicate de mandíbula", 341),
    ("Alicates", 382),
    ("Bacon enlatado", 180),
    ("Bateria AAA", 109),
    ("Bomba", 1365),
    ("Brufen", 464),
    ("Cabo eletrônico", 477),
    ("Caixa de som quebrada", 614),
    ("Capacitores", 546),
    ("Carregador 6L20", None),
    ("Carregador de AKM", 307),
    ("Carregador de alta potência", 136),
    ("Carregador M9", 136),
    ("Carregador TT-33", 273),
    ("Carregador Z008", 477),
    ("Carne de mutante", 238),
    ("Carretel de linha", 54),
    ("Cartucho de jogo", 477),
    ("Chaleira antiga", 614),
    ("Chá premium", 505),
    ("Chave de tubo", 614),
    ("Chave inglesa", 477),
    ("Cinto de fita soviético Var 1 (preto)", 2047),
    ("Cinto soviético", 1228),
    ("Comprimidos de iodo", 341),
    ("Controle remoto", 273),
    ("Curativo de campo", 6),
    ("Desinfetante", 409),
    ("Emblema de bandido", 409),
    ("Fita de aderência", 287),
    ("Fita métrica", 573),
    ("Frasco de resistência a dano", 2593),
    ("Frasco de resistência a radiação", 2593),
    ("Freio de carro enferrujado", 238),
    ("Gorro", 1365),
    ("Imã elétrico", 750),
    ("Injetor", 2388),
    ("Kasio F-91", 546),
    ("Lanterna de cabeça PETZL", 17),
    ("Mangueira ondulada", 409),
    ("Mascara de gás GP-5", 8190),
    ("Martelo", 341),
    ("Medidor de pressão", 518),
    ("Motor elétrico", 1638),
    ("Olho de carne", 819),
    ("Pano de tecido", 341),
    ("Parafusos", 307),
    ("Peroxido de hidrogênio", 204),
    ("Porcas", 302),
    ("Recipiente de filtro de excedente soviético", 819),
    ("Reprodutor de VHS", 955),
    ("Resíduos médicos", 341),
    ("Tecidos têxteis", 409),
    ("Uniforme dos mercenários", 3276),
    ("WD-40", 436),
    ("Yadulin", 853),
]


# Conexão
@contextmanager
def get_db(db_path=None):
    """
    Context manager que abre uma conexão SQLite, garante commit/rollback
    e fecha ao final.
    """
    path = Path(db_path) if db_path else get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# Inicialização
def init_db():
    """Cria as tabelas e popula os itens iniciais na primeira execução."""
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS itens (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                nome        TEXT    NOT NULL COLLATE NOCASE UNIQUE,
                categoria   TEXT    NOT NULL,
                preco       INTEGER,
                observacao  TEXT    DEFAULT ''
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS mochila (
                item_id INTEGER PRIMARY KEY,
                FOREIGN KEY (item_id) REFERENCES itens(id) ON DELETE CASCADE
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS config (
                chave TEXT PRIMARY KEY,
                valor TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS meta (
                chave TEXT PRIMARY KEY,
                valor TEXT
            )
        """)

        # Já foi populado alguma vez?
        seeded = conn.execute(
            "SELECT valor FROM meta WHERE chave = 'seeded'"
        ).fetchone()

        if not seeded:
            total = conn.execute("SELECT COUNT(*) FROM itens").fetchone()[0]
            if total == 0:
                conn.executemany(
                    "INSERT INTO itens (nome, categoria, preco, observacao) "
                    "VALUES (?, 'Diversos', ?, '')",
                    INITIAL_ITEMS,
                )
            conn.execute(
                "INSERT INTO meta (chave, valor) VALUES ('seeded', '1')"
            )

# Config genérico
def obter_config(chave: str, default=None):
    with get_db() as conn:
        row = conn.execute(
            "SELECT valor FROM config WHERE chave = ?", (chave,)
        ).fetchone()
    return row["valor"] if row else default


def definir_config(chave: str, valor: str) -> None:
    with get_db() as conn:
        conn.execute(
            "INSERT INTO config (chave, valor) VALUES (?, ?) "
            "ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor",
            (chave, str(valor)),
        )
