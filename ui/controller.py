"""Orchestrazione: collega core.api (dati) ai widget costruiti in ui.widgets."""

import threading
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

from core import api, config
from data.weather_codes import describe_weather


class WeatherController:
    """Gestisce ricerca città, caricamento meteo e aggiornamento dei widget.

    `master` è il widget su cui schedulare i callback con `.after()` per
    rientrare nel thread principale di Tkinter dopo le chiamate API in
    background.
    """

    def __init__(self, master, widgets):
        self.master = master
        self.widgets = widgets
        self.search_results = []

    def set_status(self, text):
        self.widgets.status_var.set(text)

    def on_search(self):
        query = self.widgets.search_var.get().strip()
        if not query:
            return
        self.widgets.results_list.delete(0, tk.END)
        self.set_status(f"Ricerca '{query}' in corso...")

        def task():
            try:
                results = api.geocode_city(query)
            except Exception as e:
                self.master.after(0, lambda: self.set_status(f"Errore nella ricerca: {e}"))
                return
            self.master.after(0, lambda: self._show_search_results(results))

        threading.Thread(target=task, daemon=True).start()

    def _show_search_results(self, results):
        self.search_results = results
        if not results:
            self.set_status("Nessun risultato trovato.")
            return
        for r in results:
            admin = r.get("admin1", "")
            country = r.get("country", "")
            label = (
                f"{r['name']}"
                + (f", {admin}" if admin else "")
                + (f" - {country}" if country else "")
            )
            self.widgets.results_list.insert(tk.END, label)
        self.set_status(
            f"{len(results)} risultati trovati. Doppio clic per selezionare."
        )

    def on_result_selected(self, event=None):
        sel = self.widgets.results_list.curselection()
        if not sel:
            return
        r = self.search_results[sel[0]]
        self.load_city(r["name"], r["latitude"], r["longitude"], r.get("country", ""))

    def load_city(self, name, lat, lon, country):
        self.set_status(f"Caricamento meteo per {name}...")

        def task():
            try:
                data = api.fetch_weather(lat, lon)
            except Exception as e:
                self.master.after(0, lambda: self._on_load_error(name, e))
                return
            self.master.after(0, lambda: self._update_ui(name, country, data))

        threading.Thread(target=task, daemon=True).start()

    def _on_load_error(self, name, error):
        self.set_status(f"Errore nel caricamento meteo per {name}: {error}")
        messagebox.showerror(
            "Errore", f"Impossibile scaricare il meteo per {name}.\n{error}"
        )

    def _update_ui(self, name, country, data):
        self._update_current(name, country, data)
        self._update_hourly(data)
        self._update_daily(data)
        self.set_status(f"Aggiornato alle {datetime.now().strftime('%H:%M:%S')}")

    def _update_current(self, name, country, data):
        current = data.get("current", {})
        desc, icon = describe_weather(current.get("weather_code"))

        title = name + (f", {country}" if country else "")
        self.widgets.city_label.config(text=title)
        self.widgets.temp_label.config(
            text=f"{icon} {current.get('temperature_2m', '--')}°C"
        )
        self.widgets.detail_label.config(
            text=(
                f"{desc}  •  Percepita: {current.get('apparent_temperature', '--')}°C  •  "
                f"Umidità: {current.get('relative_humidity_2m', '--')}%  •  "
                f"Vento: {current.get('wind_speed_10m', '--')} km/h"
            )
        )

    def _update_hourly(self, data):
        tree = self.widgets.hourly_tree
        for row in tree.get_children():
            tree.delete(row)

        hourly = data.get("hourly", {})
        times = hourly.get("time", [])
        temps = hourly.get("temperature_2m", [])
        codes = hourly.get("weather_code", [])

        # Il campo "current.time" è nel fuso orario locale della città
        # (richiesto con timezone="auto" in core.api.fetch_weather), lo
        # stesso usato in "hourly.time": va confrontato con quello, non con
        # datetime.now() che è nel fuso orario della macchina locale.
        current_time = data.get("current", {}).get("time")
        now = datetime.fromisoformat(current_time) if current_time else datetime.now()
        start_idx = 0
        for i, t in enumerate(times):
            if datetime.fromisoformat(t) >= now:
                start_idx = i
                break

        for i in range(
            start_idx, min(start_idx + config.HOURLY_HOURS_SHOWN, len(times))
        ):
            hour = datetime.fromisoformat(times[i]).strftime("%H:%M")
            desc, icon = describe_weather(codes[i])
            tree.insert("", tk.END, values=(hour, f"{temps[i]}°C", f"{icon} {desc}"))

    def _update_daily(self, data):
        tree = self.widgets.daily_tree
        for row in tree.get_children():
            tree.delete(row)

        daily = data.get("daily", {})
        dates = daily.get("time", [])
        mins = daily.get("temperature_2m_min", [])
        maxs = daily.get("temperature_2m_max", [])
        codes = daily.get("weather_code", [])

        giorni = ["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"]
        for i, d in enumerate(dates):
            day_label = giorni[datetime.fromisoformat(d).weekday()]
            desc, icon = describe_weather(codes[i])
            tree.insert(
                "",
                tk.END,
                values=(day_label, f"{mins[i]}°C", f"{maxs[i]}°C", f"{icon} {desc}"),
            )
