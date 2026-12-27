# main.py
from database import init_db
from ui.main_window import run


def main():
    try:
        init_db()
        run()
    except Exception:
        # Em modo .exe (windowed), não há console — mostra o erro em janela
        import traceback
        from tkinter import messagebox
        try:
            messagebox.showerror(
                "Erro fatal",
                "O programa não pôde iniciar.\n\n"
                + traceback.format_exc(),
            )
        except Exception:
            pass
        raise


if __name__ == "__main__":
    main()
