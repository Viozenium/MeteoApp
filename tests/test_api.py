"""Test per core.api: verificano parametri delle richieste e parsing delle
risposte sostituendo SESSION.get con uno stub, senza vere chiamate di rete.
"""

from datetime import datetime, timezone

import pytest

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


def test_fetch_weather_has_no_cache_time_for_fresh_data(monkeypatch):
    monkeypatch.setattr(api.SESSION, "get", lambda *a, **k: FakeResponse({}))

    assert api.fetch_weather(41.9, 12.5)["cached_at"] is None


@pytest.mark.parametrize("tzinfo", [None, timezone.utc])
def test_fetch_weather_reports_cache_time_in_utc(monkeypatch, tzinfo):
    resp = FakeResponse({})
    resp.from_cache = True
    resp.created_at = datetime(2026, 7, 24, 12, 0, tzinfo=tzinfo)
    monkeypatch.setattr(api.SESSION, "get", lambda *a, **k: resp)

    cached_at = api.fetch_weather(41.9, 12.5)["cached_at"]

    assert cached_at == datetime(2026, 7, 24, 12, 0, tzinfo=timezone.utc)


def test_cache_falls_back_to_memory_when_file_is_unusable(monkeypatch, tmp_path):
    (tmp_path / ".cache.sqlite").mkdir()  # una cartella al posto del file
    monkeypatch.setattr(api.config, "CACHE_PATH", tmp_path / ".cache")

    session = api._create_cache_session()

    assert type(session.cache).__name__ == "BaseCache"
