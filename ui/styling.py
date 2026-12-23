"""Applicazione dei temi grafici a ttk.Style e ai widget Tk nativi non gestiti da ttk."""

from data.themes import THEMES


def apply_theme(style, master, name, *, theme_buttons, results_list, status_label):
    """Applica il tema `name` a style/master e ai widget passati."""
    colors = THEMES.get(name, THEMES["chiaro"])

    bg, fg = colors["bg"], colors["fg"]
    panel_bg, tree_bg = colors["panel_bg"], colors["tree_bg"]
    accent, accent_fg = colors["accent"], colors["accent_fg"]

    master.configure(bg=bg)

    style.configure("TFrame", background=bg)
    style.configure("TLabel", background=bg, foreground=fg)
    style.configure("Accent.TLabel", background=bg, foreground=accent)
    style.configure("TLabelframe", background=bg, foreground=fg)
    style.configure("TLabelframe.Label", background=bg, foreground=fg)

    style.configure(
        "TButton", background=accent, foreground=accent_fg, borderwidth=0, padding=6
    )
    style.map("TButton", background=[("active", accent)])
    style.configure(
        "ThemeBtn.TButton",
        background=panel_bg,
        foreground=fg,
        borderwidth=1,
        relief="flat",
        padding=4,
    )
    style.map("ThemeBtn.TButton", background=[("active", panel_bg)])
    style.configure(
        "ThemeBtnActive.TButton",
        background=accent,
        foreground=accent_fg,
        borderwidth=0,
        relief="flat",
        padding=4,
    )
    style.map("ThemeBtnActive.TButton", background=[("active", accent)])

    for key, btn in theme_buttons.items():
        btn.configure(
            style="ThemeBtnActive.TButton" if key == name else "ThemeBtn.TButton"
        )

    style.configure(
        "Vertical.TScrollbar",
        background=colors["muted"],  # deve staccare dallo sfondo
        troughcolor=panel_bg,
        bordercolor=bg,
        lightcolor=colors["muted"],
        darkcolor=colors["muted"],
        arrowcolor=bg,
    )
    style.map(
        "Vertical.TScrollbar",
        background=[("disabled", bg), ("active", accent)],
        arrowcolor=[("disabled", colors["muted"]), ("active", accent_fg)],
    )

    style.configure("TEntry", fieldbackground=panel_bg, foreground=fg, insertcolor=fg)

    style.configure(
        "Treeview",
        background=tree_bg,
        fieldbackground=tree_bg,
        foreground=fg,
        rowheight=24,
    )
    style.configure("Treeview.Heading", background=accent, foreground=accent_fg)
    style.map(
        "Treeview.Heading",
        background=[("active", accent)],
        foreground=[("active", accent_fg)],
    )
    style.map(
        "Treeview",
        background=[("selected", accent)],
        foreground=[("selected", accent_fg)],
    )

    results_list.configure(
        bg=panel_bg,
        fg=fg,
        selectbackground=accent,
        selectforeground=accent_fg,
        highlightbackground=panel_bg,
        highlightcolor=accent,
    )

    status_label.configure(foreground=fg if name != "chiaro" else "#555555")
