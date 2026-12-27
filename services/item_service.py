import sqlite3
from typing import Optional

from database import get_db
from models import Item
from utils.validators import (
    validar_nome,
    validar_categoria,
    validar_preco,
    validar_observacao,
)


# Helpers
def _row_to_item(row) -> Item:
    return Item(
        id=row["id"],
        nome=row["nome"],
        categoria=row["categoria"],
        preco=row["preco"],
        observacao=row["observacao"] or "",
    )


def _order_clause(ordem: str) -> str:
    """
    Retorna a cláusula ORDER BY segura.
    Itens sem preço (NULL) ficam SEMPRE ao final.
    """
    if ordem == "nome_asc":
        return "ORDER BY nome COLLATE NOCASE ASC"
    if ordem == "nome_desc":
        return "ORDER BY nome COLLATE NOCASE DESC"
    if ordem == "preco_asc":
        return "ORDER BY (preco IS NULL) ASC, preco ASC"
    if ordem == "preco_desc":
        return "ORDER BY (preco IS NULL) ASC, preco DESC"
    raise ValueError(f"Ordem inválida: {ordem!r}")


# Consultas
def listar_itens(
    filtro_nome: Optional[str] = None,
    filtro_categoria: Optional[str] = None,
    ordem: str = "nome_asc",
) -> list[Item]:
    """Lista itens aplicando filtros e ordenação."""
    sql = "SELECT * FROM itens WHERE 1=1"
    params: list = []

    if filtro_nome:
        sql += " AND nome LIKE ? COLLATE NOCASE"
        params.append(f"%{filtro_nome.strip()}%")

    if filtro_categoria and filtro_categoria != "Todas":
        validar_categoria(filtro_categoria)
        sql += " AND categoria = ?"
        params.append(filtro_categoria)

    sql += " " + _order_clause(ordem)

    with get_db() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_row_to_item(r) for r in rows]


def obter_item(item_id: int) -> Optional[Item]:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM itens WHERE id = ?", (item_id,)
        ).fetchone()
    return _row_to_item(row) if row else None


def listar_sem_preco() -> list[Item]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM itens WHERE preco IS NULL "
            "ORDER BY nome COLLATE NOCASE ASC"
        ).fetchall()
    return [_row_to_item(r) for r in rows]


# Mutações
def criar_item(
    nome,
    categoria="Diversos",
    preco=None,
    observacao="",
) -> Item:
    nome = validar_nome(nome)
    categoria = validar_categoria(categoria)
    preco = validar_preco(preco)
    observacao = validar_observacao(observacao)

    try:
        with get_db() as conn:
            cur = conn.execute(
                "INSERT INTO itens (nome, categoria, preco, observacao) "
                "VALUES (?, ?, ?, ?)",
                (nome, categoria, preco, observacao),
            )
            item_id = cur.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError(f"Já existe um item com o nome {nome!r}.")

    return Item(
        id=item_id,
        nome=nome,
        categoria=categoria,
        preco=preco,
        observacao=observacao,
    )


def atualizar_item(
    item_id: int,
    nome,
    categoria,
    preco,
    observacao="",
) -> Item:
    nome = validar_nome(nome)
    categoria = validar_categoria(categoria)
    preco = validar_preco(preco)
    observacao = validar_observacao(observacao)

    try:
        with get_db() as conn:
            cur = conn.execute(
                "UPDATE itens SET nome=?, categoria=?, preco=?, observacao=? "
                "WHERE id=?",
                (nome, categoria, preco, observacao, item_id),
            )
            if cur.rowcount == 0:
                raise LookupError(f"Item {item_id} não encontrado.")
    except sqlite3.IntegrityError:
        raise ValueError(f"Já existe um item com o nome {nome!r}.")

    return Item(
        id=item_id,
        nome=nome,
        categoria=categoria,
        preco=preco,
        observacao=observacao,
    )


def excluir_item(item_id: int) -> None:
    with get_db() as conn:
        cur = conn.execute("DELETE FROM itens WHERE id = ?", (item_id,))
        if cur.rowcount == 0:
            raise LookupError(f"Item {item_id} não encontrado.")
