import tkinter as tk
from tkinter import ttk

# PALETA TÁTICA / MILITAR
BG_HEADER    = "#080c0a"
BG           = "#0d1210"
BG_ALT       = "#141a16"
BG_CARD      = "#171e18"
BG_INPUT     = "#1a221c"
FG           = "#c8d0c4"
FG_DIM       = "#8a9888"
FG_MUTED     = "#5a6658"
ACCENT       = "#ffb000"      # âmbar terminal militar
ACCENT_HOVER = "#ffc233"
PRIMARY      = "#3d6b35"      # verde militar
PRIMARY_HOV  = "#4a8a3f"
DANGER       = "#b83a2f"
DANGER_HOV   = "#d63a2f"
BORDER       = "#2a352a"
BORDER_LIGHT = "#3a4a3a"
SELECT_BG    = "#3a4a2a"
SELECT_FG    = "#ffd566"
BTN_BG       = "#1e2a1e"
BTN_HOV      = "#2a382a"

PROGRESS_GREEN  = "#3d8a30"
PROGRESS_YELLOW = "#e0a020"
PROGRESS_RED    = "#c8342c"

# TIPOGRAFIA
MONO = "Consolas"
UI   = "Segoe UI"

FONT_TITLE       = (MONO, 16, "bold")
FONT_SUBTITLE    = (MONO, 9)
FONT_MONO        = (MONO, 10)
FONT_MONO_BOLD   = (MONO, 10, "bold")
FONT_LABEL       = (MONO, 9, "bold")
FONT_SMALL       = (MONO, 8)
FONT_BODY        = (UI, 10)
FONT_CARD_NUM    = (MONO, 20, "bold")
FONT_CARD_TITLE  = (MONO, 8, "bold")
FONT_EMPTY_TITLE = (MONO, 13, "bold")
FONT_EMPTY_SUB   = (UI, 10)


def aplicar_tema(root):
    style = ttk.Style(root)
    style.theme_use("clam")

    # ---- Base ----
    style.configure(".", background=BG, foreground=FG, font=FONT_MONO)
    style.configure("TFrame", background=BG)
    style.configure("Header.TFrame", background=BG_HEADER)

    style.configure("TLabel", background=BG, foreground=FG, font=FONT_MONO)
    style.configure("Dim.TLabel", background=BG, foreground=FG_DIM, font=FONT_SMALL)
    style.configure("Muted.TLabel", background=BG, foreground=FG_MUTED, font=FONT_SMALL)
    style.configure("TSeparator", background=BORDER)

    # ---- Botões ----
    style.configure(
        "TButton",
        background=BTN_BG, foreground=FG,
        bordercolor=BORDER_LIGHT, focuscolor=ACCENT,
        padding=(14, 6), relief="flat", font=FONT_LABEL,
    )
    style.map(
        "TButton",
        background=[("active", BTN_HOV), ("pressed", ACCENT)],
        foreground=[("disabled", FG_MUTED), ("pressed", BG_HEADER)],
    )

    style.configure(
        "Primary.TButton",
        background=PRIMARY, foreground="#ffffff",
        bordercolor=PRIMARY, focuscolor=PRIMARY_HOV,
        padding=(14, 6), relief="flat", font=FONT_LABEL,
    )
    style.map(
        "Primary.TButton",
        background=[("active", PRIMARY_HOV), ("pressed", PRIMARY)],
    )

    style.configure(
        "Danger.TButton",
        background=DANGER, foreground="#ffffff",
        bordercolor=DANGER, focuscolor=DANGER_HOV,
        padding=(14, 6), relief="flat", font=FONT_LABEL,
    )
    style.map(
        "Danger.TButton",
        background=[("active", DANGER_HOV), ("pressed", DANGER)],
    )

    # ---- Entries ----
    style.configure(
        "TEntry",
        fieldbackground=BG_INPUT, foreground=FG,
        bordercolor=BORDER_LIGHT, insertcolor=ACCENT,
        lightcolor=BORDER_LIGHT, darkcolor=BORDER_LIGHT,
        padding=6,
    )
    style.map("TEntry", bordercolor=[("focus", ACCENT)])

    # ---- Combobox ----
    style.configure(
        "TCombobox",
        fieldbackground=BG_INPUT, background=BTN_BG,
        foreground=FG, arrowcolor=ACCENT,
        bordercolor=BORDER_LIGHT, lightcolor=BORDER_LIGHT,
        darkcolor=BORDER_LIGHT, padding=6,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", BG_INPUT)],
        foreground=[("readonly", FG)],
    )

    # ---- Treeview (MONO) ----
    style.configure(
        "Treeview",
        background=BG_ALT, fieldbackground=BG_ALT,
        foreground=FG, bordercolor=BORDER,
        rowheight=26, font=FONT_MONO,
    )
    style.configure(
        "Treeview.Heading",
        background=BG_HEADER, foreground=ACCENT,
        bordercolor=BORDER, relief="flat",
        padding=(8, 8), font=FONT_LABEL,
    )
    style.map(
        "Treeview",
        background=[("selected", SELECT_BG)],
        foreground=[("selected", SELECT_FG)],
    )
    style.map("Treeview.Heading", background=[("active", BTN_HOV)])

    # ---- Scrollbar ----
    style.configure(
        "TScrollbar",
        background=BTN_BG, troughcolor=BG_HEADER,
        bordercolor=BG_HEADER, arrowcolor=FG_DIM, width=10,
    )
    style.map("TScrollbar", background=[("active", BTN_HOV)])

    # ---- Notebook ----
    style.configure("TNotebook", background=BG, bordercolor=BORDER,
                    tabmargins=(8, 8, 8, 0))
    style.configure(
        "TNotebook.Tab",
        background=BG_HEADER, foreground=FG_MUTED,
        padding=(20, 10), bordercolor=BORDER,
        font=FONT_LABEL,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", BG)],
        foreground=[("selected", ACCENT)],
    )

    # ---- Progressbar ----
    for nome, cor in [
        ("Green.Horizontal.TProgressbar", PROGRESS_GREEN),
        ("Yellow.Horizontal.TProgressbar", PROGRESS_YELLOW),
        ("Red.Horizontal.TProgressbar", PROGRESS_RED),
    ]:
        style.configure(
            nome,
            background=cor, troughcolor=BG_HEADER,
            bordercolor=BORDER, lightcolor=cor, darkcolor=cor,
            thickness=8,
        )

    root.configure(bg=BG)


def estilo_menu(menu: tk.Menu):
    menu.configure(
        bg=BG_CARD, fg=FG,
        activebackground=ACCENT, activeforeground=BG_HEADER,
        disabledforeground=FG_MUTED,
        borderwidth=0, font=FONT_MONO,
    )
