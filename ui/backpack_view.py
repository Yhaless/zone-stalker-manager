import tkinter as tk
from tkinter import ttk, messagebox

from services import backpack_service
from ui.item_form import ItemForm
from ui.theme import (
    BG, BG_ALT, BG_CARD, BORDER, FG, FG_DIM, FG_MUTED, ACCENT,
    MONO, FONT_CARD_TITLE, FONT_CARD_NUM, FONT_SMALL,
    FONT_EMPTY_TITLE, FONT_EMPTY_SUB,
)
from utils.formatters import PRIORITY_COLORS, formatar_preco


# Diálogo de adição
class _AddItemDialog(tk.Toplevel):
    COLUMNS = ("nome", "categoria", "preco", "prioridade")
    HEADERS = {
        "nome":       ("NOME",       280, "w"),
        "categoria":  ("CATEGORIA",  130, "center"),
        "preco":      ("PREÇO",       90, "e"),
        "prioridade": ("PRIORIDADE", 150, "center"),
    }

    def __init__(self, parent, on_add):
        toplevel = parent.winfo_toplevel()
        super().__init__(toplevel)
        self._on_add = on_add
        self.configure(bg=BG)

        self.title("ADICIONAR ITEM À MOCHILA")
        self.geometry("740x520")
        self.minsize(580, 400)
        self.transient(toplevel)
        self.grab_set()

        self._search_after_id = None
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self._build_search()
        self._build_tree()
        self._build_footer()

        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.bind("<Escape>", lambda _e: self.destroy())

        self._refresh()
        self.search_entry.focus_set()

    def _build_search(self):
        frm = ttk.Frame(self, padding=(16, 14, 16, 8))
        frm.grid(row=0, column=0, sticky="ew")
        ttk.Label(frm, text="BUSCAR").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(frm, textvariable=self.search_var, width=32)
        self.search_entry.pack(side="left", padx=(8, 0))
        self.search_var.trace_add("write", self._on_search_change)

    def _build_tree(self):
        container = ttk.Frame(self)
        container.grid(row=1, column=0, sticky="nsew", padx=16)

        self.tree = ttk.Treeview(
            container, columns=self.COLUMNS,
            show="headings", selectmode="browse",
        )
        for col, (label, width, anchor) in self.HEADERS.items():
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, minwidth=60,
                             anchor=anchor, stretch=False)

        vsb = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        for prioridade, cor in PRIORITY_COLORS.items():
            self.tree.tag_configure(prioridade, background=cor)

        self.tree.bind("<Double-1>", lambda _e: self._confirm())
        self.tree.bind("<Return>",   lambda _e: self._confirm())

    def _build_footer(self):
        frm = ttk.Frame(self, padding=(16, 10, 16, 14))
        frm.grid(row=2, column=0, sticky="ew")
        self.count_label = ttk.Label(frm, text="", style="Muted.TLabel")
        self.count_label.pack(side="left")
        ttk.Button(frm, text="CANCELAR", command=self.destroy).pack(side="right")
        ttk.Button(frm, text="ADICIONAR", command=self._confirm,
                   style="Primary.TButton").pack(side="right", padx=(0, 8))

    def _on_search_change(self, *_):
        if self._search_after_id is not None:
            self.after_cancel(self._search_after_id)
        self._search_after_id = self.after(200, self._refresh)

    def _refresh(self):
        self._search_after_id = None
        for iid in self.tree.get_children():
            self.tree.delete(iid)

        filtro = self.search_var.get().strip() or None
        itens = backpack_service.listar_itens_disponiveis(filtro_nome=filtro)
        for item in itens:
            self.tree.insert(
                "", "end", iid=str(item.id),
                values=(item.nome, item.categoria,
                        formatar_preco(item.preco), item.prioridade),
                tags=(item.prioridade,),
            )
        self.count_label.config(text=f"> {len(itens)} DISPONÍVEIS")

    def _confirm(self):
        sel = self.tree.selection()
        if not sel:
            return
        self._on_add(int(sel[0]))
        self.destroy()


# View principal
class BackpackView(ttk.Frame):
    COLUMNS = ("ordem", "nome", "categoria", "preco", "prioridade")
    HEADERS = {
        "ordem":      ("#",            50, "center"),
        "nome":       ("NOME",        320, "w"),
        "categoria":  ("CATEGORIA",   140, "center"),
        "preco":      ("PREÇO",       100, "e"),
        "prioridade": ("PRIORIDADE",  170, "center"),
    }

    def __init__(self, parent, on_data_changed):
        super().__init__(parent, padding=(16, 14))
        self._on_data_changed = on_data_changed

        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        self._build_capacity_row()
        self._build_indicators_row()
        self._build_toolbar()
        self._build_tree()
        self._build_status()

        self.refresh()

    # ------------------------------------------------------------------
    def _build_capacity_row(self):
        frm = ttk.Frame(self)
        frm.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        ttk.Label(frm, text="CAPACIDADE").pack(side="left")
        self.capacity_var = tk.StringVar(
            value=str(backpack_service.obter_capacidade())
        )
        self.capacity_entry = ttk.Entry(frm, textvariable=self.capacity_var, width=6)
        self.capacity_entry.pack(side="left", padx=(8, 8))
        ttk.Button(frm, text="APLICAR", command=self._apply_capacity).pack(side="left")
        ttk.Label(frm, text="   //   cada item ocupa 1 slot",
                  style="Muted.TLabel").pack(side="left", padx=(10, 0))

        self.capacity_entry.bind("<Return>", lambda _e: self._apply_capacity())

    def _build_indicators_row(self):
        container = ttk.Frame(self)
        container.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        boxes = ttk.Frame(container)
        boxes.pack(fill="x")
        for i in range(4):
            boxes.columnconfigure(i, weight=1, uniform="card")

        self._ind = {}
        for i, (chave, titulo) in enumerate([
            ("capacidade",  "CAPACIDADE"),
            ("ocupados",    "OCUPADOS"),
            ("livres",      "LIVRES"),
            ("valor_total", "VALOR TOTAL"),
        ]):
            # Borda externa (simula 1px de borda)
            outer = tk.Frame(boxes, bg=BORDER, padx=1, pady=1)
            outer.grid(row=0, column=i, sticky="ew",
                       padx=(0 if i == 0 else 10, 0))

            card = tk.Frame(outer, bg=BG_CARD, padx=14, pady=10)
            card.pack(fill="both", expand=True)

            # Barra lateral âmbar
            tk.Frame(card, bg=ACCENT, width=3).pack(
                side="left", fill="y", padx=(0, 12)
            )

            # Conteúdo
            content = tk.Frame(card, bg=BG_CARD)
            content.pack(side="left", fill="both", expand=True)

            tk.Label(
                content, text=titulo, bg=BG_CARD, fg=FG_MUTED,
                font=FONT_CARD_TITLE,
            ).pack(anchor="w")

            val = tk.Label(
                content, text="—", bg=BG_CARD, fg=FG,
                font=FONT_CARD_NUM,
            )
            val.pack(anchor="w", pady=(4, 0))
            self._ind[chave] = val

            if chave == "valor_total":
                self._valor_note = tk.Label(
                    content, text="", bg=BG_CARD, fg=FG_MUTED,
                    font=FONT_SMALL,
                )
                self._valor_note.pack(anchor="w", pady=(2, 0))

        # Progressbar
        prog = ttk.Frame(container)
        prog.pack(fill="x", pady=(12, 0))
        self.progress = ttk.Progressbar(
            prog, mode="determinate",
            style="Green.Horizontal.TProgressbar",
        )
        self.progress.pack(side="left", fill="x", expand=True)
        self.progress_label = tk.Label(
            prog, text="0 / 0", bg=BG, fg=FG_DIM,
            font=(MONO, 9, "bold"), width=10, anchor="e",
        )
        self.progress_label.pack(side="left", padx=(10, 0))

    def _build_toolbar(self):
        bar = ttk.Frame(self)
        bar.grid(row=2, column=0, sticky="ew", pady=(0, 8))

        ttk.Button(bar, text="+ ADICIONAR ITEM",
                   command=self._add, style="Primary.TButton").pack(side="left")
        ttk.Button(bar, text="REMOVER SELECIONADO",
                   command=self._remove).pack(side="left", padx=(8, 0))
        ttk.Button(bar, text="✕ LIMPAR MOCHILA",
                   command=self._clear, style="Danger.TButton").pack(
            side="left", padx=(8, 0)
        )

    def _build_tree(self):
        container = ttk.Frame(self)
        container.grid(row=3, column=0, sticky="nsew")

        self.tree = ttk.Treeview(
            container, columns=self.COLUMNS,
            show="headings", selectmode="browse",
        )
        for col, (label, width, anchor) in self.HEADERS.items():
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, minwidth=40,
                             anchor=anchor, stretch=False)

        vsb = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        for prioridade, cor in PRIORITY_COLORS.items():
            self.tree.tag_configure(prioridade, background=cor)
        self.tree.tag_configure("primeiro", font=(MONO, 10, "bold"))

        # Empty state
        self._empty = tk.Frame(container, bg=BG_ALT)
        tk.Label(self._empty, text="▸▸ MOCHILA VAZIA",
                 font=FONT_EMPTY_TITLE, bg=BG_ALT, fg=FG_MUTED).pack()
        tk.Label(self._empty,
                 text="Use o botão + ADICIONAR ITEM para carregar itens",
                 font=FONT_EMPTY_SUB, bg=BG_ALT, fg=FG_MUTED).pack(pady=(6, 0))

        self.tree.bind("<Delete>",   lambda _e: self._remove())
        self.tree.bind("<Double-1>", lambda _e: self._edit_selected())

    def _build_status(self):
        self.status = ttk.Label(self, text="", anchor="w", style="Muted.TLabel")
        self.status.grid(row=4, column=0, sticky="ew", pady=(10, 0))

    # ------------------------------------------------------------------
    def refresh(self):
        prev_sel = self._selected_id()
        for iid in self.tree.get_children():
            self.tree.delete(iid)

        itens = backpack_service.listar_mochila()
        for pos, item in enumerate(itens, start=1):
            tags = [item.prioridade]
            if pos == 1:
                tags.append("primeiro")
            self.tree.insert(
                "", "end", iid=str(item.id),
                values=(f"{pos:02d}", item.nome, item.categoria,
                        formatar_preco(item.preco), item.prioridade),
                tags=tuple(tags),
            )

        if prev_sel is not None and self.tree.exists(str(prev_sel)):
            self.tree.selection_set(str(prev_sel))
            self.tree.focus(str(prev_sel))

        if itens:
            self._empty.place_forget()
        else:
            self._empty.place(relx=0.5, rely=0.4, anchor="center")

        self._update_indicators()
        self._update_status(itens)

    def _update_indicators(self):
        ind = backpack_service.indicadores()
        for chave in ("capacidade", "ocupados", "livres"):
            self._ind[chave].config(text=str(ind[chave]))

        valor = ind["valor_total"]
        sem = ind.get("sem_preco", 0)
        prefixo = "≥" if sem > 0 else ""
        self._ind["valor_total"].config(
            text=f"{prefixo}{formatar_preco(valor)}"
        )
        self._valor_note.config(
            text=f"+{sem} sem preço" if sem > 0 else ""
        )

        excesso = ind["ocupados"] > ind["capacidade"]
        for chave in ("ocupados", "livres"):
            self._ind[chave].config(
                fg="#d63a2f" if excesso else FG
            )

        cap = ind["capacidade"]
        ocu = ind["ocupados"]
        if cap <= 0:
            self.progress.configure(value=0, maximum=1,
                                    style="Red.Horizontal.TProgressbar")
            self.progress_label.config(text=f"{ocu} / {cap}")
            return

        ratio = ocu / cap
        st = ("Red.Horizontal.TProgressbar" if ratio >= 1.0 else
              "Yellow.Horizontal.TProgressbar" if ratio >= 0.7 else
              "Green.Horizontal.TProgressbar")
        self.progress.configure(value=min(ocu, cap), maximum=cap, style=st)
        self.progress_label.config(text=f"{ocu} / {cap}")

    def _update_status(self, itens):
        if not itens:
            self.status.config(text="> 0 ITENS NA MOCHILA")
            return
        ind = backpack_service.indicadores()
        if ind["ocupados"] > ind["capacidade"]:
            self.status.config(
                text=f"⚠  EXCESSO DE CAPACIDADE ({ind['ocupados']}/{ind['capacidade']})"
                     f"   //   DESCARTE OS ITENS DO TOPO"
            )
        else:
            self.status.config(
                text=f"> {len(itens)} ITENS   //   DESCARTE PRIMEIRO OS DO TOPO"
            )

    # ------------------------------------------------------------------
    def _selected_id(self):
        sel = self.tree.selection()
        return int(sel[0]) if sel else None

    def _apply_capacity(self):
        texto = self.capacity_var.get().strip()
        try:
            cap = int(texto)
        except ValueError:
            messagebox.showerror("Capacidade inválida",
                                 "Digite um número inteiro não negativo.",
                                 parent=self)
            return
        if cap < 0:
            messagebox.showerror("Capacidade inválida",
                                 "A capacidade não pode ser negativa.",
                                 parent=self)
            return
        backpack_service.definir_capacidade(cap)
        self.capacity_var.set(str(cap))
        self.refresh()

    def _add(self):
        def _on_add(item_id):
            backpack_service.adicionar_item(item_id)
            self.refresh()
        _AddItemDialog(self, on_add=_on_add)

    def _remove(self):
        item_id = self._selected_id()
        if item_id is None:
            messagebox.showinfo("Remover", "Selecione um item primeiro.", parent=self)
            return
        backpack_service.remover_item(item_id)
        self.refresh()

    def _clear(self):
        if not self.tree.get_children():
            return
        if not messagebox.askyesno(
            "Limpar mochila", "Remover todos os itens da mochila?",
            parent=self, icon="warning",
        ):
            return
        backpack_service.limpar_mochila()
        self.refresh()

    def _edit_selected(self):
        item_id = self._selected_id()
        if item_id is None:
            return
        form = ItemForm(self, item_id=item_id)
        if form.result is not None:
            self._on_data_changed()
