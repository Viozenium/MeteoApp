"""Chiamate alle API gratuite di Open-Meteo (geocoding + forecast)."""

import logging
import sqlite3
from datetime import timezone

import requests_cache
from retry_requests import retry

from core import config


def _create_cache_session():
    """Crea la sessione con cache su file, o in memoria se il file non è utilizzabile."""
    try:
        return requests_cache.CachedSession(
            str(config.CACHE_PATH), expire_after=config.CACHE_EXPIRATION
        )
    except (OSError, sqlite3.Error) as e:
        logging.getLogger(__name__).warning(
            "Cache su file non disponibile (%s): uso la memoria.", e
        )
        return requests_cache.CachedSession(
            backend="memory", expire_after=config.CACHE_EXPIRATION
        )


cache_session = _create_cache_session()
SESSION = retry(
    cache_session, retries=config.RETRY_COUNT, backoff_factor=config.BACKOFF_FACTOR
)


def geocode_city(name, limit=None):
    """Cerca città per nome. Restituisce una lista di risultati grezzi dall'API."""
    limit = limit or config.GEOCODING_RESULTS_LIMIT
    resp = SESSION.get(
        config.GEOCODING_URL,
        params={
            "name": name,
            "count": limit,
            "language": config.GEOCODING_LANGUAGE,
            "format": "json",
        },
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json().get("results") or []


def fetch_weather(lat, lon):
    """Scarica meteo corrente + previsioni orarie/giornaliere per una coordinata.

    Alla risposta dell'API aggiunge "cached_at": quando i dati sono stati
    scaricati se provengono dalla cache, altrimenti None.
    """
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "hourly": "temperature_2m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,weather_code",
        "timezone": "auto",
        "forecast_days": config.FORECAST_DAYS,
    }
    resp = SESSION.get(config.FORECAST_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    cached_at = resp.created_at if getattr(resp, "from_cache", False) else None
    if cached_at and cached_at.tzinfo is None:
        # Le versioni meno recenti di requests-cache usano UTC senza indicarlo.
        cached_at = cached_at.replace(tzinfo=timezone.utc)
    data["cached_at"] = cached_at
    return data
