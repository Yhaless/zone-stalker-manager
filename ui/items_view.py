import tkinter as tk
from tkinter import ttk, messagebox

from services.item_service import (
    listar_itens, obter_item, excluir_item, criar_item,
)
from ui.item_form import ItemForm
from ui.theme import (
    BG_ALT, FG_DIM, FG_MUTED, BORDER, MONO, UI,
    FONT_SMALL, FONT_EMPTY_TITLE, FONT_EMPTY_SUB,
)
from utils.formatters import PRIORITY_COLORS, formatar_preco
from utils.validators import CATEGORIAS


class ItemsView(ttk.Frame):
    COLUMNS = ("nome", "categoria", "preco", "prioridade", "observacao")
    HEADERS = {
        "nome":       ("NOME",        300, "w"),
        "categoria":  ("CATEGORIA",   140, "center"),
        "preco":      ("PREÇO",       100, "e"),
        "prioridade": ("PRIORIDADE",  170, "center"),
        "observacao": ("OBSERVAÇÃO",  340, "w"),
    }
    SORTABLE = ("nome", "preco")

    def __init__(self, parent, on_data_changed):
        super().__init__(parent, padding=(16, 14))
        self._on_data_changed = on_data_changed
        self._last_deleted = None

        self._sort_col = "nome"
        self._sort_dir = "asc"
        self._search_after_id = None

        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        self._build_toolbar()
        self._build_legend()
        self._build_tree()
        self._build_status_bar()
        self._configure_tags()

        self._update_headers()
        self.refresh()

    def _build_toolbar(self):
        bar = ttk.Frame(self)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        left = ttk.Frame(bar)
        left.pack(side="left")

        ttk.Label(left, text="BUSCAR").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(left, textvariable=self.search_var, width=22)
        self.search_entry.pack(side="left", padx=(8, 18))
        self.search_var.trace_add("write", self._on_search_change)

        ttk.Label(left, text="CATEGORIA").pack(side="left")
        self.category_var = tk.StringVar(value="Todas")
        self.category_cb = ttk.Combobox(
            left, textvariable=self.category_var,
            values=["Todas"] + CATEGORIAS,
            state="readonly", width=14,
        )
        self.category_cb.pack(side="left", padx=(8, 0))
        self.category_cb.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        right = ttk.Frame(bar)
        right.pack(side="right")

        ttk.Button(right, text="+ NOVO", command=self._add,
                   style="Primary.TButton").pack(side="left")
        ttk.Button(right, text="DUPLICAR", command=self._duplicate).pack(
            side="left", padx=(8, 0)
        )
        ttk.Button(right, text="EDITAR", command=self._edit).pack(
            side="left", padx=(6, 0)
        )
        ttk.Button(right, text="EXCLUIR", command=self._delete,
                   style="Danger.TButton").pack(side="left", padx=(8, 0))

        self.undo_btn = ttk.Button(
            right, text="↶ DESFAZER", command=self.undo_delete, state="disabled",
        )
        self.undo_btn.pack(side="left", padx=(16, 0))

    def _build_legend(self):
        frame = ttk.Frame(self)
        frame.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        ttk.Label(frame, text="PRIORIDADES:", style="Muted.TLabel").pack(
            side="left", padx=(0, 12)
        )

        for prioridade, cor in PRIORITY_COLORS.items():
            pill = tk.Frame(
                frame, bg=cor, padx=10, pady=4,
                highlightthickness=1, highlightbackground=BORDER,
            )
            pill.pack(side="left", padx=(0, 6))
            tk.Label(
                pill, text=prioridade.upper(), bg=cor, fg="#ffffff",
                font=(MONO, 8, "bold"),
            ).pack()

    def _build_tree(self):
        container = ttk.Frame(self)
        container.grid(row=2, column=0, sticky="nsew")

        self.tree = ttk.Treeview(
            container, columns=self.COLUMNS,
            show="headings", selectmode="browse",
        )
        for col, (label, width, anchor) in self.HEADERS.items():
            if col in self.SORTABLE:
                self.tree.heading(
                    col, text=label,
                    command=lambda c=col: self._toggle_sort(c),
                )
            else:
                self.tree.heading(col, text=label)
            self.tree.column(col, width=width, minwidth=60,
                             anchor=anchor, stretch=False)

        vsb = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        # ---- Empty state ----
        self._empty = tk.Frame(container, bg=BG_ALT)
        tk.Label(self._empty, text="▸▸ NO DATA",
                 font=FONT_EMPTY_TITLE, bg=BG_ALT, fg=FG_MUTED).pack()
        tk.Label(self._empty, text="Nenhum item corresponde aos filtros",
                 font=FONT_EMPTY_SUB, bg=BG_ALT, fg=FG_MUTED).pack(pady=(6, 0))

        self.tree.bind("<Double-1>", lambda _e: self._edit())
        self.tree.bind("<Delete>",   lambda _e: self._delete())

    def _configure_tags(self):
        for prioridade, cor in PRIORITY_COLORS.items():
            self.tree.tag_configure(prioridade, background=cor)

    def _build_status_bar(self):
        self.status = ttk.Label(self, text="", anchor="w", style="Muted.TLabel")
        self.status.grid(row=3, column=0, sticky="ew", pady=(10, 0))

    def _toggle_sort(self, col):
        if col == self._sort_col:
            self._sort_dir = "desc" if self._sort_dir == "asc" else "asc"
        else:
            self._sort_col = col
            self._sort_dir = "asc"
        self._update_headers()
        self.refresh()

    def _update_headers(self):
        for col, (label, _w, _a) in self.HEADERS.items():
            arrow = ""
            if col == self._sort_col:
                arrow = "  ▲" if self._sort_dir == "asc" else "  ▼"
            self.tree.heading(col, text=label + arrow)

    def _on_search_change(self, *_):
        if self._search_after_id is not None:
            self.after_cancel(self._search_after_id)
        self._search_after_id = self.after(200, self.refresh)

    def focus_search(self):
        self.search_entry.focus_set()
        self.search_entry.select_range(0, "end")

    def refresh(self):
        self._search_after_id = None
        prev_sel = self._selected_id()

        for iid in self.tree.get_children():
            self.tree.delete(iid)

        ordem = f"{self._sort_col}_{self._sort_dir}"
        filtro_nome = self.search_var.get().strip() or None
        filtro_categoria = self.category_var.get()

        itens = listar_itens(
            filtro_nome=filtro_nome,
            filtro_categoria=filtro_categoria,
            ordem=ordem,
        )

        for item in itens:
            self.tree.insert(
                "", "end", iid=str(item.id),
                values=(
                    item.nome, item.categoria,
                    formatar_preco(item.preco), item.prioridade, item.observacao,
                ),
                tags=(item.prioridade,),
            )

        if prev_sel is not None and self.tree.exists(str(prev_sel)):
            self.tree.selection_set(str(prev_sel))
            self.tree.focus(str(prev_sel))

        if itens:
            self._empty.place_forget()
        else:
            self._empty.place(relx=0.5, rely=0.4, anchor="center")

        ativos = []
        if filtro_nome:
            ativos.append(f'busca="{filtro_nome}"')
        if filtro_categoria != "Todas":
            ativos.append(f"cat={filtro_categoria}")
        extra = "   │   " + " | ".join(ativos) if ativos else ""
        self.status.config(text=f"> {len(itens)} ITENS{extra}   //   F5: ATUALIZAR")

    def _selected_id(self):
        sel = self.tree.selection()
        return int(sel[0]) if sel else None

    def _select_item(self, item_id):
        iid = str(item_id)
        if self.tree.exists(iid):
            self.tree.selection_set(iid)
            self.tree.see(iid)
            self.tree.focus(iid)

    def _add(self):
        form = ItemForm(self)
        if form.result is not None:
            self._on_data_changed()
            self._select_item(form.result.id)

    def _duplicate(self):
        item_id = self._selected_id()
        if item_id is None:
            messagebox.showinfo("Duplicar", "Selecione um item primeiro.", parent=self)
            return
        item = obter_item(item_id)
        if not item:
            messagebox.showerror("Duplicar", "Item não encontrado.", parent=self)
            return
        form = ItemForm(self, prefill=item)
        if form.result is not None:
            self._on_data_changed()
            self._select_item(form.result.id)

    def _edit(self):
        item_id = self._selected_id()
        if item_id is None:
            messagebox.showinfo("Editar", "Selecione um item primeiro.", parent=self)
            return
        form = ItemForm(self, item_id=item_id)
        if form.result is not None:
            self._on_data_changed()
            self._select_item(item_id)

    def _delete(self):
        item_id = self._selected_id()
        if item_id is None:
            messagebox.showinfo("Excluir", "Selecione um item primeiro.", parent=self)
            return
        item = obter_item(item_id)
        if not item:
            messagebox.showerror("Erro", "Item não encontrado.", parent=self)
            self._on_data_changed()
            return
        if not messagebox.askyesno(
            "Confirmar exclusão",
            f"Excluir o item?\n\n“{item.nome}”\n\nEsta ação não pode ser desfeita.",
            parent=self, icon="warning",
        ):
            return
        try:
            excluir_item(item_id)
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível excluir:\n{e}", parent=self)
            return

        self._last_deleted = item
        self.undo_btn.config(state="normal")
        self._on_data_changed()

    def has_undo(self) -> bool:
        return self._last_deleted is not None

    def undo_delete(self):
        if self._last_deleted is None:
            return
        item = self._last_deleted
        try:
            novo = criar_item(item.nome, item.categoria, item.preco, item.observacao)
        except ValueError as e:
            messagebox.showerror(
                "Desfazer",
                f"Não foi possível restaurar:\n{e}\n\n"
                f"(Provavelmente um item com o mesmo nome foi cadastrado.)",
                parent=self,
            )
            self._last_deleted = None
            self.undo_btn.config(state="disabled")
            return
        self._last_deleted = None
        self.undo_btn.config(state="disabled")
        self._on_data_changed()
        self._select_item(novo.id)
