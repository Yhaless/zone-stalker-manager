import csv

from services.item_service import listar_itens, criar_item


def exportar_itens(path) -> int:
    """Exporta TODOS os itens do banco para CSV. Retorna a contagem."""
    itens = listar_itens(ordem="nome_asc")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["nome", "categoria", "preco", "observacao"])
        for item in itens:
            w.writerow([
                item.nome,
                item.categoria,
                "" if item.preco is None else item.preco,
                item.observacao,
            ])
    return len(itens)


def importar_itens(path) -> dict:
    """
    Importa itens do CSV.
    Itens com nome já existente (case-insensitive) são ignorados.
    Retorna dict: {criados, ignorados, erros, detalhes}.
    """
    existentes = {i.nome.lower() for i in listar_itens()}
    criados = ignorados = erros = 0
    detalhes = []

    with open(path, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        for i, row in enumerate(reader, start=2):  # linha 1 = cabeçalho
            nome = (row.get("nome") or "").strip()
            categoria = (row.get("categoria") or "Diversos").strip() or "Diversos"
            preco_raw = (row.get("preco") or "").strip()
            obs = (row.get("observacao") or "").strip()

            if not nome:
                erros += 1
                detalhes.append(f"Linha {i}: nome vazio")
                continue

            if nome.lower() in existentes:
                ignorados += 1
                continue

            try:
                criar_item(nome, categoria, preco_raw, obs)
                existentes.add(nome.lower())
                criados += 1
            except ValueError as e:
                erros += 1
                detalhes.append(f"Linha {i}: {e}")

    return {
        "criados": criados,
        "ignorados": ignorados,
        "erros": erros,
        "detalhes": detalhes,
    }
