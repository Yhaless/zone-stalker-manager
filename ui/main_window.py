# ui/main_window.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from services.csv_service import exportar_itens, importar_itens
from ui.theme import (
    aplicar_tema, estilo_menu,
    BG_HEADER, BG, FG, FG_DIM, FG_MUTED, ACCENT, PRIMARY,
    BTN_HOV, DANGER,
    FONT_SUBTITLE, FONT_LABEL, FONT_SMALL, MONO,
)
from ui.items_view import ItemsView
from ui.no_price_view import NoPriceView
from ui.backpack_view import BackpackView


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ZONE STALKER // TACTICAL ITEMS MANAGEMENT")
        self.geometry("1140x830")
        self.minsize(940, 640)


        # 1) Diz ao Windows que este processo é um app próprio (taskbar/Alt+Tab)

        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "ZoneStalker.Manager.1"
            )
        except Exception:
            pass

        aplicar_tema(self)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Estado do borderless
        self._borderless = False
        self._pending_restore_borderless = False
        self._drag_data = {"x": 0, "y": 0}

        self._build_header()
        self._build_notebook()
        self._build_menubar()
        self._build_sizegrip()
        self._bind_keys()

        # Aplica borderless persistido (se houver)
        if self._load_borderless_pref():
            self._apply_borderless(True)


        # 2) Aplica o ícone na janela da taskbar (modo normal).
        #    O delay dá tempo do Windows mapear a janela.

        self.after(200, self._set_taskbar_icon)

    # HEADER (title + status + controles de janela)
    def _build_header(self):
        header = tk.Frame(self, bg=BG_HEADER, padx=24, pady=14)
        header.grid(row=0, column=0, sticky="ew")
        self._header = header

        # ---- Esquerda: título ----
        left = tk.Frame(header, bg=BG_HEADER)
        left.pack(side="left", fill="y")

        title_row = tk.Frame(left, bg=BG_HEADER)
        title_row.pack(anchor="w")
        tk.Label(title_row, text="▸▸", bg=BG_HEADER, fg=ACCENT,
                 font=(MONO, 18, "bold")).pack(side="left", padx=(0, 12))
        tk.Label(title_row, text="ZONE STALKER", bg=BG_HEADER, fg=FG,
                 font=(MONO, 18, "bold")).pack(side="left")
        tk.Label(left, text="TACTICAL ITEMS MANAGEMENT SYSTEM",
                 bg=BG_HEADER, fg=FG_MUTED,
                 font=FONT_SUBTITLE).pack(anchor="w", pady=(2, 0))

        # ---- Direita: controles + status ----
        right = tk.Frame(header, bg=BG_HEADER)
        right.pack(side="right", fill="y")

        # Controles de janela
        self._wc = tk.Frame(right, bg=BG_HEADER)
        self._wc.pack(side="right", fill="y")

        self._btn_borderless = self._make_wc_button(
            "⛶", self._toggle_borderless,
            hover_bg=ACCENT, hover_fg=BG_HEADER,
        )
        self._btn_min = self._make_wc_button(
            "─", self._minimize,
            hover_bg=BTN_HOV, hover_fg=FG,
        )
        self._btn_close = self._make_wc_button(
            "✕", self._close_app,
            hover_bg=DANGER, hover_fg="#ffffff",
        )

        self._btn_borderless.pack(side="left")
        # _btn_min e _btn_close só aparecem em borderless

        # Status (à esquerda dos controles)
        status_block = tk.Frame(right, bg=BG_HEADER)
        status_block.pack(side="right", padx=(0, 16))

        status_row = tk.Frame(status_block, bg=BG_HEADER)
        status_row.pack(anchor="e")
        tk.Label(status_row, text="●", bg=BG_HEADER, fg=PRIMARY,
                 font=(MONO, 12, "bold")).pack(side="left", padx=(0, 6))
        tk.Label(status_row, text="SYS:ONLINE", bg=BG_HEADER, fg=PRIMARY,
                 font=FONT_LABEL).pack(side="left")
        tk.Label(status_block, text="v1.0  //  DB:LOCAL",
                 bg=BG_HEADER, fg=FG_MUTED,
                 font=FONT_SMALL).pack(anchor="e", pady=(2, 0))

        # Linha âmbar embaixo
        tk.Frame(self, bg=ACCENT, height=2).grid(row=0, column=0, sticky="sew")

    def _make_wc_button(self, text, command, hover_bg=None, hover_fg=None):
        lbl = tk.Label(
            self._wc, text=text, bg=BG_HEADER, fg=FG_DIM,
            font=(MONO, 12), cursor="hand2",
            padx=10, pady=6,
        )
        lbl.bind("<Button-1>", lambda e: command())
        if hover_bg:
            def on_enter(e, l=lbl):
                l.config(bg=hover_bg)
                if hover_fg:
                    l.config(fg=hover_fg)
            def on_leave(e, l=lbl):
                l.config(bg=BG_HEADER, fg=FG_DIM)
            lbl.bind("<Enter>", on_enter)
            lbl.bind("<Leave>", on_leave)
        return lbl

    # NOTEBOOK
    def _build_notebook(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=1, column=0, sticky="nsew")

        self.items_view = ItemsView(self.notebook, on_data_changed=self._on_data_changed)
        self.no_price_view = NoPriceView(self.notebook, on_data_changed=self._on_data_changed)
        self.backpack_view = BackpackView(self.notebook, on_data_changed=self._on_data_changed)

        self.notebook.add(self.items_view,    text="  TODOS OS ITENS  ")
        self.notebook.add(self.no_price_view, text="  SEM PREÇO  ")
        self.notebook.add(self.backpack_view, text="  MOCHILA  ")

    # MENU
    def _build_menubar(self):
        menubar = tk.Menu(self)
        estilo_menu(menubar)

        self._menu_arq = tk.Menu(menubar, tearoff=0)
        estilo_menu(self._menu_arq)
        self._menu_arq.add_command(label="EXPORTAR CSV...", command=self._export_csv)
        self._menu_arq.add_command(label="IMPORTAR CSV...", command=self._import_csv)
        self._menu_arq.add_separator()
        self._menu_arq.add_command(
            label="MODO SEM BORDAS (F11)",
            command=self._toggle_borderless,
        )
        self._menu_borderless_idx = self._menu_arq.index("end")
        self._menu_arq.add_separator()
        self._menu_arq.add_command(label="SAIR", command=self._close_app)
        menubar.add_cascade(label="ARQUIVO", menu=self._menu_arq)

        self.config(menu=menubar)

    def _update_menu_label(self):
        label = (
            "VOLTAR À JANELA COM BORDAS (F11)" if self._borderless
            else "MODO SEM BORDAS (F11)"
        )
        try:
            self._menu_arq.entryconfig(self._menu_borderless_idx, label=label)
        except Exception:
            pass

    # SIZE GRIP
    def _build_sizegrip(self):
        self._sizegrip = ttk.Sizegrip(self)
        # Colocado via place() só em borderless

    # TECLAS
    def _bind_keys(self):
        self.bind("<F5>", lambda _e: self._on_data_changed())
        self.bind("<Control-f>", self._on_ctrl_f)
        self.bind("<Control-z>", self._on_ctrl_z)
        self.bind("<F11>", self._on_f11)
        self.bind("<Map>", self._on_map_event, add="+")

    def _on_f11(self, _event=None):
        self._toggle_borderless()
        return "break"

    def _on_ctrl_f(self, _e):
        self.notebook.select(0)
        self.items_view.focus_search()
        return "break"

    def _on_ctrl_z(self, _event=None):
        focus = self.focus_get()
        if focus is not None and focus.winfo_class() in (
            "Entry", "TEntry", "Text", "TCombobox"
        ):
            return None
        if self.items_view.has_undo():
            self.items_view.undo_delete()
            return "break"
        return None

    def _on_data_changed(self):
        self.items_view.refresh()
        self.no_price_view.refresh()
        self.backpack_view.refresh()

    # BORDERLESS
    def _toggle_borderless(self):
        self._apply_borderless(not self._borderless)

    def _apply_borderless(self, enable):
        if enable:
            self.overrideredirect(True)
            self._borderless = True
            self._btn_min.pack(side="left")
            self._btn_close.pack(side="left")
            self._bind_drag()
            self._sizegrip.place(relx=1.0, rely=1.0, anchor="se")
            self.after(100, self._fix_taskbar_visibility)
        else:
            self.overrideredirect(False)
            self._borderless = False
            self._btn_min.pack_forget()
            self._btn_close.pack_forget()
            self._sizegrip.place_forget()
        self._update_menu_label()
        self._save_borderless_pref(enable)

    def _bind_drag(self):
        skip = {self._btn_min, self._btn_close, self._btn_borderless}

        def on_press(e):
            if e.widget in skip:
                return
            self._drag_data["x"] = e.x_root - self.winfo_x()
            self._drag_data["y"] = e.y_root - self.winfo_y()

        def on_drag(e):
            if e.widget in skip:
                return
            x = e.x_root - self._drag_data["x"]
            y = e.y_root - self._drag_data["y"]
            self.geometry(f"+{x}+{y}")

        def bind_recursive(w):
            w.bind("<Button-1>", on_press, add="+")
            w.bind("<B1-Motion>", on_drag, add="+")
            for c in w.winfo_children():
                bind_recursive(c)

        bind_recursive(self._header)

    def _minimize(self):
        if self._borderless:
            self.overrideredirect(False)
            self._pending_restore_borderless = True
        self.iconify()

    def _on_map_event(self, _event=None):
        if self._pending_restore_borderless:
            self._pending_restore_borderless = False
            self.after(20, self._reapply_borderless_after_minimize)

    def _reapply_borderless_after_minimize(self):
        if self._borderless and self.state() != "iconic":
            self.overrideredirect(True)
            self._fix_taskbar_visibility()

    def _fix_taskbar_visibility(self):
        """Força entrada na taskbar mesmo com overrideredirect(True)."""
        if not self._borderless:
            return
        try:
            import ctypes
            u32 = ctypes.windll.user32
            hwnd = self.winfo_id()
            parent = u32.GetParent(hwnd)
            if parent:
                hwnd = parent
            GWL_EXSTYLE = -20
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080
            style = u32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            style = (style & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
            u32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
        except Exception:
            pass

        # 👇 Define o ícone na janela "pai" (taskbar / Alt+Tab)
        self._set_taskbar_icon()

    def _set_taskbar_icon(self):
        """
        Envia o icon.ico para a janela real que aparece na barra de tarefas.
        Funciona tanto no modo normal quanto no borderless.
        """
        try:
            import ctypes
            from utils.resources import resource_path

            ico_path = str(resource_path("icon.ico"))
            u32 = ctypes.windll.user32

            # Pega a janela "pai" (a que o Windows exibe na taskbar)
            hwnd = self.winfo_id()
            parent = u32.GetParent(hwnd)
            if parent:
                hwnd = parent

            # Carrega o ícone do disco
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x00000010
            LR_DEFAULTSIZE = 0x00000040
            ico = u32.LoadImageW(
                None, ico_path, IMAGE_ICON, 0, 0,
                LR_LOADFROMFILE | LR_DEFAULTSIZE,
            )
            if not ico:
                return

            WM_SETICON = 0x0080
            ICON_SMALL = 0
            ICON_BIG = 1
            u32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, ico)
            u32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, ico)

            # Também define o ícone da classe da janela (para Alt+Tab)
            SetClassLongPtrW = u32.SetClassLongPtrW
            GCLP_HICON = -14
            GCLP_HICONSM = -34
            SetClassLongPtrW(hwnd, GCLP_HICON, ico)
            SetClassLongPtrW(hwnd, GCLP_HICONSM, ico)
        except Exception:
            pass

    def _close_app(self):
        self.destroy()

    # Persistência do modo borderless
    def _load_borderless_pref(self):
        try:
            from database import obter_config
            return obter_config("modo_borderless", "0") == "1"
        except Exception:
            return False

    def _save_borderless_pref(self, value):
        try:
            from database import definir_config
            definir_config("modo_borderless", "1" if value else "0")
        except Exception:
            pass

    # CSV
    def _export_csv(self):
        path = filedialog.asksaveasfilename(
            parent=self, defaultextension=".csv",
            filetypes=[("CSV", "*.csv"), ("Todos os arquivos", "*.*")],
            initialfile="zone_stalker_itens.csv",
            title="Exportar itens para CSV",
        )
        if not path:
            return
        try:
            n = exportar_itens(path)
        except Exception as e:
            messagebox.showerror("Exportar CSV", f"Erro:\n{e}", parent=self)
            return
        messagebox.showinfo("Exportar CSV", f"{n} itens exportados para:\n{path}", parent=self)

    def _import_csv(self):
        path = filedialog.askopenfilename(
            parent=self,
            filetypes=[("CSV", "*.csv"), ("Todos os arquivos", "*.*")],
            title="Importar itens de CSV",
        )
        if not path:
            return
        try:
            res = importar_itens(path)
        except Exception as e:
            messagebox.showerror("Importar CSV", f"Erro:\n{e}", parent=self)
            return

        msg = (
            f"Importados: {res['criados']}\n"
            f"Ignorados: {res['ignorados']}\n"
            f"Erros: {res['erros']}"
        )
        if res["detalhes"]:
            msg += "\n\n" + "\n".join(res["detalhes"][:10])
        messagebox.showinfo("Importar CSV", msg, parent=self)
        self._on_data_changed()


def run():
    app = MainWindow()
    app.mainloop()
