# Limites da prioridade (inclusivos)
LIMITE_PEGA = 1000
LIMITE_SE_SOBRAR = 300

PRIORITY_COLORS = {
    "Pega":             "#2e5c3a",  # verde escuro
    "Se sobrar espaço": "#5c5a2e",  # amarelo/oliva escuro
    "Deixa":            "#5c2e2e",  # vermelho escuro
    "Sem preço":        "#3c3c3c",  # cinza escuro
}


def calcular_prioridade(preco) -> str:
    """Retorna a prioridade textual a partir do preço (int ou None)."""
    if preco is None:
        return "Sem preço"
    if preco >= LIMITE_PEGA:
        return "Pega"
    if preco >= LIMITE_SE_SOBRAR:
        return "Se sobrar espaço"
    return "Deixa"


def formatar_preco(preco) -> str:
    """Formata preço com ponto como separador de milhar. None vira '—'."""
    if preco is None:
        return "—"
    return f"{preco:,}".replace(",", ".")
