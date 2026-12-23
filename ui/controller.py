"""Orchestrazione: collega core.api (dati) ai widget costruiti in ui.widgets."""

import threading
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

from core import api, config
from data.weather_codes import describe_weather


def _or_dash(value):
    """Segnaposto per i valori mancanti: l'API può omettere un campo o darlo null."""
    return "--" if value is None else value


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
        self._latest_request = {}

    def set_status(self, text):
        self.widgets.status_var.set(text)

    def _run_in_background(self, kind, work, on_success, on_error):
        """Esegue `work` in un thread e ne consegna l'esito nel thread di Tkinter.

        Se nel frattempo è partita un'altra richiesta dello stesso `kind`,
        l'esito viene scartato: conta solo l'ultima azione dell'utente.
        """
        request_id = self._latest_request.get(kind, 0) + 1
        self._latest_request[kind] = request_id

        def deliver(callback, value):
            if self._latest_request[kind] == request_id:
                callback(value)

        def task():
            # L'eccezione va copiata in `value`: Python cancella `e` alla fine
            # dell'except, mentre il callback viene eseguito più tardi.
            try:
                callback, value = on_success, work()
            except Exception as e:
                callback, value = on_error, e
            self.master.after(0, lambda: deliver(callback, value))

        threading.Thread(target=task, daemon=True).start()

    def on_search(self):
        query = self.widgets.search_var.get().strip()
        if not query:
            return
        self.set_status(f"Ricerca '{query}' in corso...")
        self._run_in_background(
            "search",
            work=lambda: api.geocode_city(query),
            on_success=self._show_search_results,
            on_error=lambda e: self.set_status(f"Errore nella ricerca: {e}"),
        )

    def _show_search_results(self, results):
        # Lista visibile e search_results vanno aggiornate insieme: gli indici
        # devono sempre corrispondere.
        self.search_results = results
        self.widgets.results_list.delete(0, tk.END)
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
        self.widgets.results_list.selection_set(0)
        self.set_status(
            f"{len(results)} risultati trovati. Doppio clic o Invio per selezionare."
        )

    def on_result_selected(self, event=None):
        sel = self.widgets.results_list.curselection()
        if not sel:
            return
        r = self.search_results[sel[0]]
        self.load_city(r["name"], r["latitude"], r["longitude"], r.get("country", ""))

    def load_city(self, name, lat, lon, country):
        self.set_status(f"Caricamento meteo per {name}...")
        self._run_in_background(
            "weather",
            work=lambda: api.fetch_weather(lat, lon),
            on_success=lambda data: self._update_ui(name, country, data),
            on_error=lambda e: self._on_load_error(name, e),
        )

    def _on_load_error(self, name, error):
        self.set_status(f"Errore nel caricamento meteo per {name}: {error}")
        messagebox.showerror(
            "Errore",
            f"Impossibile scaricare il meteo per {name}.\n{error}",
            parent=self.master,
        )

    def _update_ui(self, name, country, data):
        self._update_current(name, country, data)
        self._update_hourly(data)
        self._update_daily(data)
        cached_at = data.get("cached_at")
        if cached_at:
            when = cached_at.astimezone().strftime("%d/%m alle %H:%M")
            self.set_status(f"Dati dalla cache, scaricati il {when}")
        else:
            self.set_status(f"Aggiornato alle {datetime.now().strftime('%H:%M:%S')}")

    def _update_current(self, name, country, data):
        current = data.get("current", {})
        desc, icon = describe_weather(current.get("weather_code"))

        title = name + (f", {country}" if country else "")
        self.widgets.city_label.config(text=title)
        self.widgets.temp_label.config(
            text=f"{icon} {_or_dash(current.get('temperature_2m'))}°C"
        )
        self.widgets.detail_label.config(
            text=(
                f"{desc}  •  Percepita: {_or_dash(current.get('apparent_temperature'))}°C  •  "
                f"Umidità: {_or_dash(current.get('relative_humidity_2m'))}%  •  "
                f"Vento: {_or_dash(current.get('wind_speed_10m'))} km/h"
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
        start_idx = len(times)  # se sono tutte passate non mostra nulla
        for i, t in enumerate(times):
            if datetime.fromisoformat(t) >= now:
                start_idx = i
                break

        for i in range(
            start_idx, min(start_idx + config.HOURLY_HOURS_SHOWN, len(times))
        ):
            hour = datetime.fromisoformat(times[i]).strftime("%H:%M")
            desc, icon = describe_weather(codes[i])
            tree.insert(
                "",
                tk.END,
                values=(hour, f"{_or_dash(temps[i])}°C", f"{icon} {desc}"),
            )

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
            day = datetime.fromisoformat(d)
            day_label = f"{giorni[day.weekday()]} {day.strftime('%d/%m')}"
            desc, icon = describe_weather(codes[i])
            tree.insert(
                "",
                tk.END,
                values=(
                    day_label,
                    f"{_or_dash(mins[i])}°C",
                    f"{_or_dash(maxs[i])}°C",
                    f"{icon} {desc}",
                ),
            )
