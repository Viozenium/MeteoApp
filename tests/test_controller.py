"""Test per ui.controller.WeatherController: verificano la formattazione dei
dati meteo nei widget e il collegamento con core.api, usando gli stub definiti
in conftest.py al posto di widget Tk e thread reali.
"""

from datetime import datetime, timedelta, timezone

import ui.controller as controller_module
from ui.controller import WeatherController


def make_controller(fake_master, fake_widgets):
    return WeatherController(fake_master, fake_widgets)


def test_update_current_formats_temperature_and_details(fake_master, fake_widgets):
    ctrl = make_controller(fake_master, fake_widgets)
    data = {
        "current": {
            "temperature_2m": 21.5,
            "apparent_temperature": 20.0,
            "relative_humidity_2m": 55,
            "wind_speed_10m": 12,
            "weather_code": 0,
        }
    }

    ctrl._update_current("Roma", "Italia", data)

    assert fake_widgets.city_label.text == "Roma, Italia"
    assert "21.5°C" in fake_widgets.temp_label.text
    assert "Percepita: 20.0°C" in fake_widgets.detail_label.text
    assert "Umidità: 55%" in fake_widgets.detail_label.text


def test_update_hourly_starts_from_current_time_in_city_timezone(
    fake_master, fake_widgets
):
    """`current.time` è nel fuso orario locale della città (vedi core.api,
    timezone="auto"): la tabella deve partire da lì, non da datetime.now()
    della macchina, che può appartenere a un fuso diverso (bug corretto in
    precedenza)."""
    ctrl = make_controller(fake_master, fake_widgets)
    data = {
        "current": {"time": "2026-07-24T14:00"},
        "hourly": {
            "time": [
                "2026-07-24T12:00",
                "2026-07-24T13:00",
                "2026-07-24T14:00",
                "2026-07-24T15:00",
            ],
            "temperature_2m": [20, 21, 22, 23],
            "weather_code": [0, 0, 0, 0],
        },
    }

    ctrl._update_hourly(data)

    hours_shown = [row[0] for row in fake_widgets.hourly_tree.rows]
    assert hours_shown == ["14:00", "15:00"]


def test_update_hourly_falls_back_to_now_without_current_time(
    fake_master, fake_widgets
):
    ctrl = make_controller(fake_master, fake_widgets)
    now = datetime.now()
    past = now - timedelta(hours=2)
    soon = now + timedelta(hours=1)
    later = now + timedelta(hours=2)

    data = {
        "hourly": {
            "time": [past.isoformat(), soon.isoformat(), later.isoformat()],
            "temperature_2m": [10, 11, 12],
            "weather_code": [0, 0, 0],
        }
    }

    ctrl._update_hourly(data)

    hours_shown = [row[0] for row in fake_widgets.hourly_tree.rows]
    assert hours_shown == [soon.strftime("%H:%M"), later.strftime("%H:%M")]


def test_update_daily_shows_italian_weekday_and_date(fake_master, fake_widgets):
    ctrl = make_controller(fake_master, fake_widgets)
    dates = ["2026-07-24", "2026-07-25"]
    data = {
        "daily": {
            "time": dates,
            "temperature_2m_min": [18, 19],
            "temperature_2m_max": [28, 29],
            "weather_code": [0, 61],
        }
    }

    ctrl._update_daily(data)

    days_shown = [row[0] for row in fake_widgets.daily_tree.rows]
    assert days_shown == ["Ven 24/07", "Sab 25/07"]


def test_on_search_populates_results_list(fake_master, fake_widgets, monkeypatch):
    monkeypatch.setattr(
        controller_module.api,
        "geocode_city",
        lambda query: [{"name": "Roma", "admin1": "Lazio", "country": "Italia"}],
    )
    ctrl = make_controller(fake_master, fake_widgets)
    fake_widgets.search_var.set("Roma")

    ctrl.on_search()

    assert fake_widgets.results_list.items == ["Roma, Lazio - Italia"]
    assert ctrl.search_results[0]["name"] == "Roma"


def test_on_search_reports_error_status(fake_master, fake_widgets, monkeypatch):
    def raise_error(query):
        raise RuntimeError("rete non disponibile")

    monkeypatch.setattr(controller_module.api, "geocode_city", raise_error)
    ctrl = make_controller(fake_master, fake_widgets)
    fake_widgets.search_var.set("Roma")

    ctrl.on_search()

    assert "Errore nella ricerca" in fake_widgets.status_var.get()


def test_on_search_ignores_empty_query(fake_master, fake_widgets, monkeypatch):
    called = []
    monkeypatch.setattr(
        controller_module.api, "geocode_city", lambda query: called.append(query)
    )
    ctrl = make_controller(fake_master, fake_widgets)
    fake_widgets.search_var.set("   ")

    ctrl.on_search()

    assert called == []


def test_load_city_updates_current_panel(fake_master, fake_widgets, monkeypatch):
    data = {"current": {"temperature_2m": 30, "weather_code": 0}}
    monkeypatch.setattr(controller_module.api, "fetch_weather", lambda lat, lon: data)
    ctrl = make_controller(fake_master, fake_widgets)

    ctrl.load_city("Tokyo", 35.6, 139.7, "Giappone")

    assert fake_widgets.city_label.text == "Tokyo, Giappone"


def test_on_result_selected_loads_the_selected_city(
    fake_master, fake_widgets, monkeypatch
):
    ctrl = make_controller(fake_master, fake_widgets)
    ctrl.search_results = [
        {"name": "Roma", "latitude": 41.9, "longitude": 12.5, "country": "Italia"}
    ]
    fake_widgets.results_list._selection = (0,)

    calls = {}

    def fake_fetch_weather(lat, lon):
        calls["coords"] = (lat, lon)
        return {"current": {}}

    monkeypatch.setattr(controller_module.api, "fetch_weather", fake_fetch_weather)

    ctrl.on_result_selected()

    assert calls["coords"] == (41.9, 12.5)
    assert fake_widgets.city_label.text == "Roma, Italia"


def raise_network_error(*args):
    raise RuntimeError("rete non disponibile")


def test_search_error_is_shown_when_callback_runs_later(
    deferred_master, fake_widgets, monkeypatch
):
    monkeypatch.setattr(controller_module.api, "geocode_city", raise_network_error)
    ctrl = make_controller(deferred_master, fake_widgets)
    fake_widgets.search_var.set("Roma")

    ctrl.on_search()
    deferred_master.callbacks.pop()()

    assert "rete non disponibile" in fake_widgets.status_var.get()


def test_load_error_is_shown_when_callback_runs_later(
    deferred_master, fake_widgets, monkeypatch
):
    dialogs = []
    monkeypatch.setattr(controller_module.api, "fetch_weather", raise_network_error)
    monkeypatch.setattr(
        controller_module.messagebox,
        "showerror",
        lambda title, message, **kwargs: dialogs.append(message),
    )
    ctrl = make_controller(deferred_master, fake_widgets)

    ctrl.load_city("Roma", 41.9, 12.5, "Italia")
    deferred_master.callbacks.pop()()

    assert "rete non disponibile" in fake_widgets.status_var.get()
    assert len(dialogs) == 1 and "rete non disponibile" in dialogs[0]


def test_late_result_of_an_older_search_is_ignored(
    deferred_master, fake_widgets, monkeypatch
):
    monkeypatch.setattr(
        controller_module.api, "geocode_city", lambda query: [{"name": query}]
    )
    ctrl = make_controller(deferred_master, fake_widgets)
    for query in ("Roma", "Tokyo"):
        fake_widgets.search_var.set(query)
        ctrl.on_search()

    for callback in reversed(deferred_master.callbacks):  # Roma risponde per ultima
        callback()

    assert fake_widgets.results_list.items == ["Tokyo"]
    assert ctrl.search_results == [{"name": "Tokyo"}]


def test_new_search_replaces_previous_results(fake_master, fake_widgets, monkeypatch):
    monkeypatch.setattr(
        controller_module.api, "geocode_city", lambda query: [{"name": query}]
    )
    ctrl = make_controller(fake_master, fake_widgets)
    for query in ("Roma", "Tokyo"):
        fake_widgets.search_var.set(query)
        ctrl.on_search()

    assert fake_widgets.results_list.items == ["Tokyo"]


def test_late_weather_of_an_older_city_is_ignored(
    deferred_master, fake_widgets, monkeypatch
):
    monkeypatch.setattr(
        controller_module.api, "fetch_weather", lambda lat, lon: {"current": {}}
    )
    ctrl = make_controller(deferred_master, fake_widgets)
    ctrl.load_city("Roma", 41.9, 12.5, "")
    ctrl.load_city("Tokyo", 35.6, 139.7, "")

    for callback in reversed(deferred_master.callbacks):
        callback()

    assert fake_widgets.city_label.text == "Tokyo"


def test_status_shows_when_cached_data_was_downloaded(fake_master, fake_widgets):
    ctrl = make_controller(fake_master, fake_widgets)
    cached_at = datetime(2026, 7, 24, 12, 0, tzinfo=timezone.utc)

    ctrl._update_ui("Roma", "Italia", {"cached_at": cached_at})

    expected = cached_at.astimezone().strftime("%d/%m alle %H:%M")
    assert expected in fake_widgets.status_var.get()


def test_update_hourly_shows_nothing_when_all_hours_are_past(fake_master, fake_widgets):
    ctrl = make_controller(fake_master, fake_widgets)
    data = {
        "current": {"time": "2026-07-24T23:15"},
        "hourly": {
            "time": ["2026-07-24T22:00", "2026-07-24T23:00"],
            "temperature_2m": [20, 21],
            "weather_code": [0, 0],
        },
    }

    ctrl._update_hourly(data)

    assert fake_widgets.hourly_tree.rows == []


def test_null_values_are_shown_as_dashes(fake_master, fake_widgets):
    ctrl = make_controller(fake_master, fake_widgets)
    data = {
        "current": {"time": "2026-07-24T14:00", "temperature_2m": None},
        "hourly": {
            "time": ["2026-07-24T14:00"],
            "temperature_2m": [None],
            "weather_code": [None],
        },
        "daily": {
            "time": ["2026-07-24"],
            "temperature_2m_min": [None],
            "temperature_2m_max": [None],
            "weather_code": [None],
        },
    }

    ctrl._update_ui("Roma", "Italia", data)

    assert "--°C" in fake_widgets.temp_label.text
    assert fake_widgets.hourly_tree.rows[0][1] == "--°C"
    assert fake_widgets.daily_tree.rows[0][1:3] == ("--°C", "--°C")


def test_first_search_result_is_preselected(fake_master, fake_widgets, monkeypatch):
    """Così dalla lista basta premere Invio per aprire il primo risultato."""
    monkeypatch.setattr(
        controller_module.api,
        "geocode_city",
        lambda query: [{"name": "Roma"}, {"name": "Romania"}],
    )
    ctrl = make_controller(fake_master, fake_widgets)
    fake_widgets.search_var.set("Roma")

    ctrl.on_search()

    assert fake_widgets.results_list.curselection() == (0,)
