"""Costruzione dei widget dell'interfaccia (nessuna logica di business)."""

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk


@dataclass
class AppWidgets:
    theme_buttons: dict
    search_var: tk.StringVar
    results_list: tk.Listbox
    city_label: ttk.Label
    temp_label: ttk.Label
    detail_label: ttk.Label
    hourly_tree: ttk.Treeview
    daily_tree: ttk.Treeview
    status_var: tk.StringVar
    status_label: ttk.Label


def build_header(parent, *, on_theme_select, on_info):
    frame = ttk.Frame(parent)
    frame.pack(fill=tk.X, pady=(0, 8))

    ttk.Label(frame, text="Meteo App", font=("Segoe UI", 14, "bold")).pack(
        side=tk.LEFT
    )

    right = ttk.Frame(frame)
    right.pack(side=tk.RIGHT)

    ttk.Button(right, text="ℹ Info", width=8, command=on_info).pack(
        side=tk.RIGHT, padx=(8, 0)
    )

    theme_frame = ttk.Frame(right)
    theme_frame.pack(side=tk.RIGHT)
    theme_buttons = {}
    for key, label in (
        ("chiaro", "☀ Chiaro"),
        ("scuro", "🌙 Scuro"),
        ("colorato", "🎨 Colorato"),
    ):
        btn = ttk.Button(
            theme_frame,
            text=label,
            width=10,
            takefocus=False,
            command=lambda k=key: on_theme_select(k),
        )
        btn.pack(side=tk.LEFT, padx=2)
        theme_buttons[key] = btn

    return theme_buttons


def build_search_bar(parent, *, on_search, on_result_selected):
    frame = ttk.Frame(parent)
    frame.pack(fill=tk.X, pady=(0, 8))

    search_var = tk.StringVar()
    entry = ttk.Entry(frame, textvariable=search_var)
    entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
    entry.bind("<Return>", lambda e: on_search())

    ttk.Button(frame, text="Cerca", command=on_search).pack(
        side=tk.LEFT, padx=(6, 0)
    )

    results_frame = ttk.Frame(parent)
    results_frame.pack(fill=tk.X, pady=(0, 8))
    # exportselection=False: selezionare testo altrove non deve togliere la
    # selezione dalla lista.
    results_list = tk.Listbox(
        results_frame,
        height=4,
        relief="flat",
        highlightthickness=1,
        exportselection=False,
    )
    scrollbar = ttk.Scrollbar(results_frame, command=results_list.yview)
    results_list.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    results_list.pack(side=tk.LEFT, fill=tk.X, expand=True)
    results_list.bind("<Double-Button-1>", on_result_selected)
    results_list.bind("<Return>", on_result_selected)

    return search_var, results_list


def build_favorites(parent, *, favorites, on_select_city):
    frame = ttk.Frame(parent)
    frame.pack(fill=tk.X, pady=(0, 10))
    ttk.Label(frame, text="Preferite:").pack(side=tk.LEFT)
    for name, lat, lon, country in favorites:
        ttk.Button(
            frame,
            text=name,
            command=lambda n=name, la=lat, lo=lon, c=country: on_select_city(
                n, la, lo, c
            ),
        ).pack(side=tk.LEFT, padx=4)


def build_current_panel(parent):
    panel = ttk.LabelFrame(parent, text="Meteo corrente", padding=10)
    panel.pack(fill=tk.X, pady=(0, 10))

    city_label = ttk.Label(
        panel, text="Nessuna città selezionata", font=("Segoe UI", 13, "bold")
    )
    city_label.pack(anchor="w")

    temp_label = ttk.Label(
        panel, text="--", font=("Segoe UI", 28), style="Accent.TLabel"
    )
    temp_label.pack(anchor="w")

    detail_label = ttk.Label(panel, text="", font=("Segoe UI", 10))
    detail_label.pack(anchor="w")

    return city_label, temp_label, detail_label


def build_forecast_tables(parent):
    tables_frame = ttk.Frame(parent)
    tables_frame.pack(fill=tk.BOTH, expand=True)

    hourly_frame = ttk.LabelFrame(tables_frame, text="Prossime ore", padding=6)
    hourly_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))
    hourly_tree = ttk.Treeview(
        hourly_frame, columns=("ora", "temp", "meteo"), show="headings", height=8
    )
    for col, text, w in (
        ("ora", "Ora", 60),
        ("temp", "Temp.", 60),
        ("meteo", "Meteo", 140),
    ):
        hourly_tree.heading(col, text=text)
        hourly_tree.column(col, width=w, anchor="center")
    hourly_tree.pack(fill=tk.BOTH, expand=True)

    daily_frame = ttk.LabelFrame(tables_frame, text="Prossimi giorni", padding=6)
    daily_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    daily_tree = ttk.Treeview(
        daily_frame,
        columns=("giorno", "min", "max", "meteo"),
        show="headings",
        height=8,
    )
    for col, text, w in (
        ("giorno", "Giorno", 80),
        ("min", "Min", 50),
        ("max", "Max", 50),
        ("meteo", "Meteo", 140),
    ):
        daily_tree.heading(col, text=text)
        daily_tree.column(col, width=w, anchor="center")
    daily_tree.pack(fill=tk.BOTH, expand=True)

    return hourly_tree, daily_tree


def build_status_bar(parent):
    status_var = tk.StringVar(value="Pronto.")
    status_label = ttk.Label(parent, textvariable=status_var)
    status_label.pack(side=tk.BOTTOM, anchor="w", pady=(8, 0))
    return status_var, status_label


def build_all(
    parent,
    *,
    favorites,
    on_search,
    on_result_selected,
    on_select_city,
    on_theme_select,
    on_info,
):
    """Costruisce tutti i widget dell'app e restituisce i riferimenti utili a controller/styling."""
    # Per prima: pack toglie spazio agli ultimi widget inseriti, e la barra di
    # stato deve restare visibile anche quando la finestra è piccola.
    status_var, status_label = build_status_bar(parent)
    theme_buttons = build_header(parent, on_theme_select=on_theme_select, on_info=on_info)
    search_var, results_list = build_search_bar(
        parent, on_search=on_search, on_result_selected=on_result_selected
    )
    build_favorites(parent, favorites=favorites, on_select_city=on_select_city)
    city_label, temp_label, detail_label = build_current_panel(parent)
    hourly_tree, daily_tree = build_forecast_tables(parent)

    return AppWidgets(
        theme_buttons=theme_buttons,
        search_var=search_var,
        results_list=results_list,
        city_label=city_label,
        temp_label=temp_label,
        detail_label=detail_label,
        hourly_tree=hourly_tree,
        daily_tree=daily_tree,
        status_var=status_var,
        status_label=status_label,
    )
