import tkinter as tk
from tkinter import ttk, messagebox

from services.item_service import (
    criar_item, atualizar_item, obter_item,
)
from ui.theme import BG, BG_INPUT, FG, BORDER, ACCENT
from utils.validators import CATEGORIAS


class ItemForm(tk.Toplevel):
    def __init__(self, parent, item_id: int | None = None, prefill=None):
        toplevel = parent.winfo_toplevel() if hasattr(parent, "winfo_toplevel") else parent
        super().__init__(toplevel)

        self.item_id = item_id
        self.result = None

        self.title("EDITAR ITEM" if item_id else "NOVO ITEM")
        self.resizable(False, False)
        self.transient(toplevel)
        self.grab_set()
        self.configure(bg=BG)

        self._build()

        if item_id is not None:
            self._load_item()
        elif prefill is not None:
            self._prefill(prefill)

        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.bind("<Escape>", lambda _e: self._cancel())
        self.bind("<Return>", lambda _e: self._save())

        self.nome_entry.focus_set()
        self.wait_window(self)

    def _build(self):
        frm = ttk.Frame(self, padding=14)
        frm.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frm, text="NOME *").grid(row=0, column=0, sticky="w", pady=4)
        self.nome_var = tk.StringVar()
        self.nome_entry = ttk.Entry(frm, textvariable=self.nome_var, width=44)
        self.nome_entry.grid(row=0, column=1, sticky="ew", pady=4, padx=(10, 0))

        ttk.Label(frm, text="CATEGORIA *").grid(row=1, column=0, sticky="w", pady=4)
        self.categoria_var = tk.StringVar(value=CATEGORIAS[-1])
        self.categoria_cb = ttk.Combobox(
            frm, textvariable=self.categoria_var,
            values=CATEGORIAS, state="readonly", width=42,
        )
        self.categoria_cb.grid(row=1, column=1, sticky="ew", pady=4, padx=(10, 0))

        ttk.Label(frm, text="PREÇO").grid(row=2, column=0, sticky="w", pady=4)
        self.preco_var = tk.StringVar()
        self.preco_entry = ttk.Entry(frm, textvariable=self.preco_var, width=44)
        self.preco_entry.grid(row=2, column=1, sticky="ew", pady=4, padx=(10, 0))
        ttk.Label(
            frm,
            text="vazio = sem preço   //   apenas inteiros, sem pontos",
            style="Muted.TLabel",
        ).grid(row=3, column=1, sticky="w", padx=(10, 0))

        ttk.Label(frm, text="OBSERVAÇÃO").grid(row=4, column=0, sticky="nw", pady=4)
        self.obs_text = tk.Text(
            frm, width=44, height=4, wrap="word",
            bg=BG_INPUT, fg=FG, insertbackground=ACCENT,
            relief="flat", highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=ACCENT,
        )
        self.obs_text.grid(row=4, column=1, sticky="ew", pady=4, padx=(10, 0))

        ttk.Label(frm, text="PRIORIDADE").grid(row=5, column=0, sticky="w", pady=4)
        self.prioridade_label = tk.Label(
            frm, text="  —  ", font=("Consolas", 10, "bold"),
            bg=BG, fg=FG, padx=6, pady=3,
        )
        self.prioridade_label.grid(row=5, column=1, sticky="w", padx=(10, 0))

        btns = ttk.Frame(frm)
        btns.grid(row=6, column=0, columnspan=2, sticky="e", pady=(14, 0))
        ttk.Button(btns, text="CANCELAR", command=self._cancel).grid(
            row=0, column=0, padx=(0, 8)
        )
        ttk.Button(btns, text="SALVAR", command=self._save,
                   style="Primary.TButton").grid(row=0, column=1)

        frm.columnconfigure(1, weight=1)
        self.preco_var.trace_add("write", self._update_prioridade_preview)

    def _load_item(self):
        item = obter_item(self.item_id)
        if not item:
            messagebox.showerror("Erro", f"Item {self.item_id} não encontrado.", parent=self)
            self.destroy()
            return
        self._fill(item)

    def _prefill(self, item):
        self._fill(item, suffix=" (cópia)")

    def _fill(self, item, suffix=""):
        self.nome_var.set(item.nome + suffix)
        self.categoria_var.set(item.categoria)
        self.preco_var.set("" if item.preco is None else str(item.preco))
        self.obs_text.delete("1.0", "end")
        self.obs_text.insert("1.0", item.observacao or "")
        self._update_prioridade_preview()

    def _update_prioridade_preview(self, *_):
        from utils.formatters import calcular_prioridade, PRIORITY_COLORS
        from utils.validators import validar_preco

        texto = self.preco_var.get().strip()
        try:
            preco = validar_preco(texto)
        except ValueError:
            self.prioridade_label.config(
                text="  ⚠ PREÇO INVÁLIDO  ",
                bg="#5c1f1f", fg="#ffdddd",
            )
            return

        prioridade = calcular_prioridade(preco)
        cor = PRIORITY_COLORS.get(prioridade, "#3c3c3c")
        self.prioridade_label.config(
            text=f"  {prioridade.upper()}  ",
            bg=cor, fg="#ffffff",
        )

    def _save(self):
        nome = self.nome_var.get()
        categoria = self.categoria_var.get()
        preco = self.preco_var.get()
        observacao = self.obs_text.get("1.0", "end").strip()

        try:
            if self.item_id is None:
                item = criar_item(nome, categoria, preco, observacao)
            else:
                item = atualizar_item(
                    self.item_id, nome, categoria, preco, observacao
                )
        except ValueError as e:
            messagebox.showerror("Erro de validação", str(e), parent=self)
            return
        except LookupError as e:
            messagebox.showerror("Erro", str(e), parent=self)
            return

        self.result = item
        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()
