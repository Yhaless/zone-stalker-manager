import tkinter as tk
from tkinter import ttk, messagebox

from services.item_service import listar_sem_preco
from ui.item_form import ItemForm
from ui.theme import BG_ALT, FG_MUTED, FONT_EMPTY_TITLE, FONT_EMPTY_SUB, MONO
from utils.formatters import PRIORITY_COLORS


class NoPriceView(ttk.Frame):
    COLUMNS = ("nome", "categoria", "observacao")
    HEADERS = {
        "nome":       ("NOME",        360, "w"),
        "categoria":  ("CATEGORIA",   150, "center"),
        "observacao": ("OBSERVAÇÃO",  420, "w"),
    }

    def __init__(self, parent, on_data_changed):
        super().__init__(parent, padding=(16, 14))
        self._on_data_changed = on_data_changed

        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        self._build_header()
        self._build_toolbar()
        self._build_tree()
        self._build_status()

        self.refresh()

    def _build_header(self):
        frm = ttk.Frame(self)
        frm.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        tk.Label(
            frm, text="▸ PENDÊNCIAS DE MERCADO",
            bg="#0d1210", fg="#ffb000",
            font=(MONO, 11, "bold"),
        ).pack(side="left")

        ttk.Label(
            frm, text="   itens que ainda precisam ter o valor descoberto",
            style="Muted.TLabel",
        ).pack(side="left")

    def _build_toolbar(self):
        bar = ttk.Frame(self)
        bar.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        self.edit_btn = ttk.Button(
            bar, text="DEFINIR PREÇO", command=self._edit,
            style="Primary.TButton",
        )
        self.edit_btn.pack(side="left")
        ttk.Button(bar, text="↻ ATUALIZAR", command=self.refresh).pack(
            side="left", padx=(8, 0)
        )

    def _build_tree(self):
        container = ttk.Frame(self)
        container.grid(row=2, column=0, sticky="nsew")

        self.tree = ttk.Treeview(
            container, columns=self.COLUMNS,
            show="headings", selectmode="browse",
        )
        for col, (label, width, anchor) in self.HEADERS.items():
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, minwidth=80,
                             anchor=anchor, stretch=False)

        vsb = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        self.tree.tag_configure(
            "Sem preço", background=PRIORITY_COLORS["Sem preço"]
        )

        # Empty state
        self._empty = tk.Frame(container, bg=BG_ALT)
        tk.Label(self._empty, text="▸▸ ALL CLEAR",
                 font=FONT_EMPTY_TITLE, bg=BG_ALT, fg=FG_MUTED).pack()
        tk.Label(self._empty, text="Todos os itens já têm preço cadastrado",
                 font=FONT_EMPTY_SUB, bg=BG_ALT, fg=FG_MUTED).pack(pady=(6, 0))

        self.tree.bind("<Double-1>", lambda _e: self._edit())
        self.tree.bind("<Return>",   lambda _e: self._edit())

    def _build_status(self):
        self.status = ttk.Label(self, text="", anchor="w", style="Muted.TLabel")
        self.status.grid(row=3, column=0, sticky="ew", pady=(10, 0))

    def refresh(self):
        prev_sel = self._selected_id()
        for iid in self.tree.get_children():
            self.tree.delete(iid)

        itens = listar_sem_preco()
        for item in itens:
            self.tree.insert(
                "", "end", iid=str(item.id),
                values=(item.nome, item.categoria, item.observacao),
                tags=("Sem preço",),
            )

        if prev_sel is not None and self.tree.exists(str(prev_sel)):
            self.tree.selection_set(str(prev_sel))
            self.tree.focus(str(prev_sel))

        if itens:
            self._empty.place_forget()
            self.status.config(
                text=f"> {len(itens)} ITENS PENDENTES   //   CONSULTAR MERCADO"
            )
            self.edit_btn.config(state="normal")
        else:
            self._empty.place(relx=0.5, rely=0.4, anchor="center")
            self.status.config(text="> 0 ITENS PENDENTES")
            self.edit_btn.config(state="disabled")

    def _selected_id(self):
        sel = self.tree.selection()
        return int(sel[0]) if sel else None

    def _edit(self):
        item_id = self._selected_id()
        if item_id is None:
            messagebox.showinfo(
                "Definir preço", "Selecione um item primeiro.", parent=self
            )
            return
        form = ItemForm(self, item_id=item_id)
        if form.result is not None:
            self._on_data_changed()
