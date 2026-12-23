"""Finestra principale della Meteo App (composition root: assembla widget, styling e controller)."""

import tkinter as tk
from tkinter import ttk

from core import config
from data.themes import THEMES
from ui import styling, widgets
from ui.controller import WeatherController
from ui.info_window import show_info_window


class MeteoApp(ttk.Frame):
    def __init__(self, master, theme_name=None):
        super().__init__(master, padding=12)
        self.pack(fill=tk.BOTH, expand=True)
        self.master = master
        self.current_theme = theme_name or config.DEFAULT_THEME

        self.style = ttk.Style(master)
        self.style.theme_use("clam")

        self.widgets = widgets.build_all(
            self,
            favorites=config.FAVORITE_CITIES,
            on_search=lambda: self.controller.on_search(),
            on_result_selected=lambda e: self.controller.on_result_selected(e),
            on_select_city=lambda n, la, lo, c: self.controller.load_city(n, la, lo, c),
            on_theme_select=self.apply_theme,
            on_info=lambda: show_info_window(self.master, self.current_theme),
        )
        self.controller = WeatherController(self, self.widgets)

        theme_name = self.current_theme
        self.apply_theme(theme_name if theme_name in THEMES else "chiaro", persist=False)

    def apply_theme(self, name, persist=True):
        styling.apply_theme(
            self.style,
            self.master,
            name,
            theme_buttons=self.widgets.theme_buttons,
            results_list=self.widgets.results_list,
            status_label=self.widgets.status_label,
        )
        self.current_theme = name
        if persist:
            try:
                config.save_default_theme(name)
            except OSError as e:
                self.controller.set_status(
                    f"Tema applicato, ma non salvato per il prossimo avvio: {e}"
                )
