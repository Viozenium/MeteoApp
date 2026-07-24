"""Test per core.api: verificano parametri delle richieste e parsing delle
risposte sostituendo SESSION.get con uno stub, senza vere chiamate di rete.
"""

import core.api as api


class FakeResponse:
    def __init__(self, json_data):
        self._json_data = json_data

    def raise_for_status(self):
        pass

    def json(self):
        return self._json_data


def test_geocode_city_returns_results_list(monkeypatch):
    captured = {}

    def fake_get(url, params, timeout):
        captured["url"] = url
        captured["params"] = params
        return FakeResponse({"results": [{"name": "Roma"}]})

    monkeypatch.setattr(api.SESSION, "get", fake_get)

    results = api.geocode_city("Roma")

    assert results == [{"name": "Roma"}]
    assert captured["url"] == api.config.GEOCODING_URL
    assert captured["params"]["name"] == "Roma"


def test_geocode_city_missing_results_key_returns_empty_list(monkeypatch):
    monkeypatch.setattr(api.SESSION, "get", lambda *a, **k: FakeResponse({}))

    assert api.geocode_city("Atlantide") == []


def test_geocode_city_uses_configured_limit_by_default(monkeypatch):
    captured = {}

    def fake_get(url, params, timeout):
        captured["params"] = params
        return FakeResponse({"results": []})

    monkeypatch.setattr(api.SESSION, "get", fake_get)

    api.geocode_city("Roma")

    assert captured["params"]["count"] == api.config.GEOCODING_RESULTS_LIMIT


def test_fetch_weather_passes_coordinates_and_forecast_days(monkeypatch):
    captured = {}

    def fake_get(url, params, timeout):
        captured["params"] = params
        return FakeResponse({"current": {}})

    monkeypatch.setattr(api.SESSION, "get", fake_get)

    api.fetch_weather(41.9, 12.5)

    assert captured["params"]["latitude"] == 41.9
    assert captured["params"]["longitude"] == 12.5
    assert captured["params"]["forecast_days"] == api.config.FORECAST_DAYS
