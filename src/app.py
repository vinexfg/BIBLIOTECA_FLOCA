import sys
import tkinter as tk

from ui import BibliotecaApp


def _ativar_dpi():
    """Evita a janela borrada em telas com escala acima de 100%."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def main():
    _ativar_dpi()
    root = tk.Tk()
    BibliotecaApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
