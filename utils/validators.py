CATEGORIAS = [
    "Armas",
    "Munição",
    "Equipamento",
    "Alimentos",
    "Cosméticos",
    "Médicos",
    "Ferramentas",
    "Eletrônicos",
    "Diversos",
]


def validar_nome(nome) -> str:
    if nome is None:
        raise ValueError("Nome é obrigatório.")
    texto = str(nome).strip()
    if not texto:
        raise ValueError("Nome é obrigatório.")
    return texto


def validar_categoria(categoria) -> str:
    if categoria not in CATEGORIAS:
        raise ValueError(
            f"Categoria inválida: {categoria!r}. "
            f"Use uma de: {', '.join(CATEGORIAS)}."
        )
    return categoria


def validar_preco(preco) -> int | None:
    """
    Aceita:
      - None ou string vazia -> None (NULL no banco)
      - int >= 0
      - string de dígitos (ex.: '1365')
    Rejeita números com separadores (ex.: '1.365').
    """
    if preco is None:
        return None

    if isinstance(preco, int):
        if preco < 0:
            raise ValueError("Preço não pode ser negativo.")
        return preco

    texto = str(preco).strip()
    if texto == "":
        return None

    if "." in texto or "," in texto:
        raise ValueError(
            "Digite apenas números inteiros, sem pontos ou vírgulas. "
            "Exemplo: 1365 (não 1.365)."
        )

    if not texto.isdigit():
        raise ValueError("Preço deve ser um número inteiro positivo.")

    return int(texto)


def validar_observacao(observacao) -> str:
    if observacao is None:
        return ""
    return str(observacao).strip()
