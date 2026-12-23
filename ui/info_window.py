"""Finestra "Info / About" dell'applicazione.

I colori seguono il tema attivo nella finestra principale (vedi data/themes.py),
così l'aspetto resta coerente con il resto dell'app.
"""

import sys
import tkinter as tk
import webbrowser
from pathlib import Path

if __name__ == "__main__":
    # Eseguito direttamente come script: rende importabili core e data.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import config
from data.themes import THEMES

AUTHOR = config.__author__
VERSION = config.__version__
GITHUB_LABEL = "Viozenium"
GITHUB_URL = "https://github.com/Viozenium"
# Attribuzione e link richiesti dalla licenza dei dati (CC BY 4.0).
WEATHER_DATA_LABEL = "Open-Meteo.com (CC BY 4.0)"
WEATHER_DATA_URL = "https://open-meteo.com/en/licence"


def _darken(hex_color, factor=0.85):
    """Scurisce leggermente un colore esadecimale (usato per l'hover del bottone)."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
    r, g, b = (max(0, int(c * factor)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def show_info_window(parent, theme_name="scuro"):
    """Apre la finestra Info come Toplevel modale di `parent`, colorata secondo il tema attivo."""
    colors = THEMES.get(theme_name, THEMES["scuro"])
    bg = colors["bg"]
    fg = colors["fg"]
    divider = colors["panel_bg"]
    highlight = colors["accent"]
    highlight_fg = colors["accent_fg"]
    muted = colors["muted"]

    info_win = tk.Toplevel(parent)
    info_win.title("Info")
    info_win.geometry("360x300")
    info_win.resizable(False, False)
    info_win.configure(bg=bg)
    if parent.winfo_viewable():
        # Su Windows una finestra transient di un parent nascosto resta invisibile.
        info_win.transient(parent)
    info_win.grab_set()

    def close():
        info_win.grab_release()
        info_win.destroy()

    info_win.protocol("WM_DELETE_WINDOW", close)

    tk.Frame(info_win, bg=highlight, height=3).pack(fill="x")
    hdr = tk.Frame(info_win, bg=bg, padx=28, pady=18)
    hdr.pack(fill="x")
    tk.Label(
        hdr, text="◈  ABOUT", font=("Courier New", 16, "bold"), bg=bg, fg=highlight
    ).pack(anchor="w")

    tk.Frame(info_win, bg=divider, height=1).pack(fill="x", padx=28)

    body = tk.Frame(info_win, bg=bg, padx=28, pady=20)
    body.pack(fill="both", expand=True)

    def row(label, value, url=None):
        f = tk.Frame(body, bg=bg)
        f.pack(fill="x", pady=5)
        tk.Label(
            f,
            text=label,
            font=("Courier New", 10),
            bg=bg,
            fg=muted,
            width=10,
            anchor="w",
        ).pack(side="left")
        value_label = tk.Label(
            f,
            text=value,
            font=("Courier New", 10, "bold"),
            bg=bg,
            fg=highlight if url else fg,
            anchor="w",
        )
        value_label.pack(side="left")
        if url:
            value_label.config(cursor="hand2")
            value_label.bind("<Button-1>", lambda e: webbrowser.open(url))
            value_label.bind("<Enter>", lambda e: value_label.config(fg=fg))
            value_label.bind("<Leave>", lambda e: value_label.config(fg=highlight))

    row("Author", AUTHOR)
    row("Version", VERSION)
    row("GitHub", GITHUB_LABEL, url=GITHUB_URL)
    row("Dati", WEATHER_DATA_LABEL, url=WEATHER_DATA_URL)

    tk.Frame(info_win, bg=divider, height=1).pack(fill="x")
    tk.Button(
        info_win,
        text="Chiudi",
        font=("Courier New", 10, "bold"),
        bg=highlight,
        fg=highlight_fg,
        activebackground=_darken(highlight),
        activeforeground=highlight_fg,
        relief="flat",
        bd=0,
        padx=20,
        pady=8,
        command=close,
    ).pack(pady=12)

    return info_win


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    root.wait_window(show_info_window(root, theme_name="scuro"))
    root.destroy()
