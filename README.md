# Zone Stalker — Gerenciador de Itens

Programa desktop para Windows que funciona como catálogo pessoal de itens e preços do jogo **Zone Stalker**, com foco em decisões rápidas sobre o que carregar na mochila.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/Tkinter-stdlib-3776AB)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D4?logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

---

## Sobre

No jogo, você só descobre o valor de um item no momento da venda, e a mochila tem capacidade limitada. Este programa resolve isso:

- **Catálogo persistente** de itens e preços
- **Prioridades automáticas** calculadas pelo preço (Pega / Se sobrar espaço / Deixa / Sem preço)
- **Tela "Sem preço"** para os itens que você ainda precisa consultar no mercado
- **Tela "Mochila"** com ordenação inteligente de descarte, indicadores de ocupação e valor total
- **Tema escuro tático** com estética militar, tipografia monoespaçada e modo sem bordas

---

## Funcionalidades

### Gerenciamento de itens
- CRUD completo com formulário próprio (`Toplevel`)
- Validações: nome único (case-insensitive), categoria da lista, preço inteiro
- Preço `NULL` para itens ainda sem valor descoberto
- **Duplicar item** para cadastrar variantes rapidamente
- **Desfazer exclusão** (Ctrl+Z fora de campos de texto)

### Pesquisa, filtro e ordenação
- Pesquisa parcial por nome (com debounce de 200ms)
- Filtro por categoria (9 categorias predefinidas)
- Ordenação clicando no cabeçalho: **Nome** e **Preço** (asc/desc)
- Itens sem preço **sempre no fim**, em qualquer direção de ordenação

### Sistema de prioridades
| Prioridade | Preço | Cor |
|---|---|---|
| 🟢 **Pega** | ≥ 1.000 | verde |
| 🟡 **Se sobrar espaço** | 300 – 999 | amarelo |
| 🔴 **Deixa** | < 300 | vermelho |
| ⬜ **Sem preço** | NULL | cinza |

As prioridades são **derivadas** do preço (nunca persistidas) — qualquer alteração de preço recalcula imediatamente as cores.

### Tela "Sem preço"
- Lista só os itens com `preco IS NULL`
- Duplo-clique abre o formulário para registrar o valor descoberto
- A lista se atualiza sozinha quando o preço é cadastrado

### Tela "Mochila"
- Capacidade máxima configurável (persistente)
- Cada item ocupa 1 slot (colocar cada espaço que cada item ocupa corretamente demoraria muito)
- **Ordenação por prioridade de descarte**:
  1. `Deixa` (mais barato primeiro)
  2. `Se sobrar espaço` (mais barato primeiro)
  3. `Pega` (mais barato primeiro)
  4. `Sem preço` (por nome)
- **Indicadores ao vivo**: capacidade, ocupados, livres, valor total
- **Barra de progresso** colorida (verde/amarelo/vermelho)
- **Aviso de valor incompleto**: `≥ 12.450` quando há itens sem preço
- Item `#1` em negrito (primeiro candidato a descarte)

### Extras
- **Tema escuro militar**: verde-preto + âmbar, Consolas (mono), labels em CAPS
- **Modo sem bordas** (F11): HUD de jogo, com drag pelo header, minimize/close customizados e sizegrip
- **Export/Import CSV** (UTF-8 BOM, merge inteligente)
- **Persistência**: itens, mochila, capacidade e modo borderless
- **`.exe` standalone** com ícone embutido e banco em `%APPDATA%\ZoneStalker\`

---

## Instalação

### Opção 1 — Rodar como `.exe` (usuário final)

1. Baixe `ZoneStalker.exe` na aba [Releases](../../releases)
2. Duplo-clique — pronto
3. O banco é criado em `%APPDATA%\ZoneStalker\data\zone_stalker.db`

### Opção 2 — Rodar do código-fonte (desenvolvedor)

**Requisitos:**
- Python 3.10+
- Windows 10/11
- Tkinter (vem com Python no Windows)

```bash
git clone https://github.com/SEU_USUARIO/zone-stalker-manager.git
cd zone-stalker-manager
python main.py
```

Na primeira execução, o banco é criado automaticamente em `data/zone_stalker.db` com **66 itens pré-cadastrados**.

---

## Testes

```bash
python -m unittest discover -s tests -v
```

**29 testes automatizados** cobrindo:
- Criação automática do banco e carga inicial
- CRUD + validações (nome único case-insensitive, categoria, preço)
- Limites de prioridade (`NULL / 0 / 299 / 300 / 999 / 1000`)
- Ordenação numérica com `NULL` no fim (asc e desc)
- Pesquisa parcial + filtro combinados
- Mochila: valor total, capacidade, ordem de descarte
- Export/Import CSV

---

## Arquitetura

```text
zone_stalker_manager/
├── main.py                  # Ponto de entrada
├── database.py              # Conexão, criação, carga inicial
├── models.py                # Dataclass Item
├── services/
│   ├── item_service.py      # CRUD + filtros + ordenação
│   ├── backpack_service.py  # Mochila (valor, espaços, descarte)
│   └── csv_service.py       # Export/Import CSV
├── ui/
│   ├── main_window.py       # Notebook + header + borderless
│   ├── items_view.py        # Aba "Todos os itens"
│   ├── no_price_view.py     # Aba "Sem preço"
│   ├── backpack_view.py     # Aba "Mochila"
│   ├── item_form.py         # Formulário (novo/editar/duplicar)
│   └── theme.py             # Tema tático (cores + tipografia)
├── utils/
│   ├── validators.py        # Validação de nome/categoria/preço
│   ├── formatters.py        # Prioridade, formatação, cores
│   └── resources.py         # Path resolver (dev vs .exe)
├── tests/                   # 29 testes unittest
└── data/                    # Banco SQLite (gitignored)
```

**Princípios:**
- **Separação estrita**: banco ↔ services ↔ UI. Nenhum SQL na interface
- **Prioridade derivada**: nunca persistida — impossível ficar defasada
- **Callback único**: `_on_data_changed()` sincroniza as 3 views
- **SQL parametrizado**: zero concatenação de valores

---

## Gerar o `.exe`

```bash
pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed ^
    --name ZoneStalker --icon=icon.ico ^
    --add-data "icon.ico;." main.py
```

Saída: `dist/ZoneStalker.exe` (~15 MB).

O banco vai para `%APPDATA%\ZoneStalker\data\` (detecção via `sys.frozen`) — não fica dentro da pasta do executável, o que evita perda de dados.

---

## Ícone

O ícone (`icon.ico`) é gerado pelo script `make_icon.py` (requer `pip install pillow`). Três opções temáticas:

- ☢️ Trefoil de radiação
- 🎭 Máscara de gás
- 🔤 Monograma "ZS"

```bash
pip install pillow
python make_icon.py
```

---

## Autor e créditos

**Idealizado e desenvolvido por Yhales Mangini** ([@Yhaless](https://github.com/Yhaless))

Este projeto foi criado do zero como ferramenta pessoal para o jogo **Zone Stalker**. A ideia, o design, o código e a implementação são de minha autoria.

### Sobre o jogo

**Zone Stalker** é uma obra de seus respectivos criadores e distribuidores. Este projeto:

- ❌ **Não** é afiliado, patrocinado ou endossado pelos criadores do jogo
- ❌ **Não** redistribui assets, código ou conteúdo do jogo
- ❌ **Não** tem fins comerciais — é uma ferramenta de uso pessoal/hobby
- ✅ Apenas cataloga dados que **o próprio jogador** descobre manualmente no jogo

Se você é criador do Zone Stalker e tem alguma questão sobre este projeto, entre em contato.

---

## Licença

Este projeto está licenciado sob a **[PolyForm Noncommercial License 1.0.0](LICENSE)**.

### Em resumo:

| Ação | Permitido? |
|---|---|
| Usar para fins pessoais / hobby / estudo | ✅ Sim |
| Modificar o código | ✅ Sim |
| Compartilhar o código (original ou modificado) | ✅ Sim |
| **Manter os créditos ao autor original** | ⚠️ **Obrigatório** |
| **Uso comercial / venda** | ❌ **Proibido** |
| **Remover créditos / alegar autoria** | ❌ **Proibido** |
| **Redistribuir assets do jogo** | ❌ **Proibido** |

Para uso comercial ou outras permissões além das cobertas por esta licença, entre em contato com o autor.
