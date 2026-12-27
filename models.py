from dataclasses import dataclass
from typing import Optional


@dataclass
class Item:
    id: Optional[int] = None
    nome: str = ""
    categoria: str = "Diversos"
    preco: Optional[int] = None
    observacao: str = ""

    @property
    def prioridade(self) -> str:
        from utils.formatters import calcular_prioridade
        return calcular_prioridade(self.preco)
