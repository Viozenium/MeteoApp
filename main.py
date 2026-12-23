"""Punto di ingresso della Meteo App."""

import tkinter as tk

from core import config
from ui.app import MeteoApp


def meteo_window(parent, standalone=False):
    """
    Crea la finestra Meteo come Toplevel di `parent`.
    Se standalone=True, alla chiusura viene chiusa anche `parent`
    (evita che il processo Python resti "fantasma" in console
    quando questo script viene eseguito da solo).
    """
    win = tk.Toplevel(parent)
    win.title("Meteo App")
    win.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")

    MeteoApp(win)

    # Altezza minima = quella richiesta dal contenuto, se lo schermo la consente.
    win.update_idletasks()
    win.minsize(
        max(680, win.winfo_reqwidth()),
        min(win.winfo_reqheight(), win.winfo_screenheight() - 80),
    )

    def on_close():
        win.destroy()
        if standalone:
            parent.quit()
            parent.destroy()

    win.protocol("WM_DELETE_WINDOW", on_close)
    return win


def main():
    """Avvia l'app da sola (usata anche dal comando `meteo-app`)."""
    app = tk.Tk()
    app.withdraw()
    meteo_window(app, standalone=True)
    app.mainloop()


if __name__ == "__main__":
    main()
