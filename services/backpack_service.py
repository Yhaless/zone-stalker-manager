from typing import Optional

from database import get_db
from models import Item

CAPACIDADE_PADRAO = 20


def _row_to_item(row) -> Item:
    return Item(
        id=row["id"],
        nome=row["nome"],
        categoria=row["categoria"],
        preco=row["preco"],
        observacao=row["observacao"] or "",
    )


# Capacidade
def obter_capacidade() -> int:
    with get_db() as conn:
        row = conn.execute(
            "SELECT valor FROM config WHERE chave = 'mochila_capacidade'"
        ).fetchone()
    return int(row["valor"]) if row else CAPACIDADE_PADRAO


def definir_capacidade(capacidade: int) -> None:
    if capacidade < 0:
        raise ValueError("Capacidade não pode ser negativa.")
    with get_db() as conn:
        conn.execute(
            "INSERT INTO config (chave, valor) VALUES ('mochila_capacidade', ?) "
            "ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor",
            (str(int(capacidade)),),
        )


# Composição da mochila
def adicionar_item(item_id: int) -> None:
    """Adiciona um item à mochila. Ocupa 1 espaço por item."""
    with get_db() as conn:
        existe = conn.execute(
            "SELECT 1 FROM itens WHERE id = ?", (item_id,)
        ).fetchone()
        if not existe:
            raise LookupError(f"Item {item_id} não existe.")
        conn.execute(
            "INSERT OR IGNORE INTO mochila (item_id) VALUES (?)",
            (item_id,),
        )


def remover_item(item_id: int) -> None:
    with get_db() as conn:
        conn.execute(
            "DELETE FROM mochila WHERE item_id = ?", (item_id,)
        )


def limpar_mochila() -> None:
    with get_db() as conn:
        conn.execute("DELETE FROM mochila")


# Ordenação por prioridade de descarte
_DISCARD_ORDER_SQL = """
ORDER BY
    CASE
        WHEN preco IS NULL     THEN 4   -- Sem preço por último
        WHEN preco < 300       THEN 1   -- Deixa
        WHEN preco < 1000      THEN 2   -- Se sobrar espaço
        ELSE 3                          -- Pega
    END,
    (preco IS NULL) ASC,
    preco ASC,
    nome COLLATE NOCASE ASC
"""


def listar_mochila() -> list[Item]:
    """
    Retorna itens da mochila já ordenados por prioridade de descarte:
      1. Deixa (menor preço primeiro)
      2. Se sobrar espaço
      3. Pega
      4. Sem preço (ordenados por nome)
    """
    with get_db() as conn:
        rows = conn.execute(
            f"""
            SELECT i.* FROM itens i
            JOIN mochila m ON i.id = m.item_id
            {_DISCARD_ORDER_SQL}
            """
        ).fetchall()
    return [_row_to_item(r) for r in rows]

def listar_itens_disponiveis(filtro_nome=None):
    """Itens do catálogo que ainda não estão na mochila."""
    sql = "SELECT * FROM itens WHERE id NOT IN (SELECT item_id FROM mochila)"
    params = []
    if filtro_nome:
        sql += " AND nome LIKE ? COLLATE NOCASE"
        params.append(f"%{filtro_nome.strip()}%")
    sql += " ORDER BY nome COLLATE NOCASE ASC"
    with get_db() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_row_to_item(r) for r in rows]

# Indicadores
def calcular_valor_total() -> int:
    """Soma dos preços dos itens com preço cadastrado."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(i.preco), 0) AS total "
            "FROM itens i JOIN mochila m ON i.id = m.item_id "
            "WHERE i.preco IS NOT NULL"
        ).fetchone()
    return int(row["total"])


def indicadores() -> dict:
    with get_db() as conn:
        ocupados = conn.execute("SELECT COUNT(*) FROM mochila").fetchone()[0]
        total = conn.execute(
            "SELECT COALESCE(SUM(i.preco), 0) FROM itens i "
            "JOIN mochila m ON i.id = m.item_id "
            "WHERE i.preco IS NOT NULL"
        ).fetchone()[0]
        sem_preco = conn.execute(
            "SELECT COUNT(*) FROM itens i "
            "JOIN mochila m ON i.id = m.item_id "
            "WHERE i.preco IS NULL"
        ).fetchone()[0]

    capacidade = obter_capacidade()
    return {
        "capacidade": capacidade,
        "ocupados": int(ocupados),
        "livres": max(0, capacidade - int(ocupados)),
        "valor_total": int(total),
        "sem_preco": int(sem_preco),
    }
