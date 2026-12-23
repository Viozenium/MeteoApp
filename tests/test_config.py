"""Test per il salvataggio del tema in .env (core.config.save_default_theme)."""

import pytest
from dotenv import dotenv_values

import core.config as config


@pytest.fixture(autouse=True)
def restore_default_theme(monkeypatch):
    """save_default_theme modifica config.DEFAULT_THEME: ripristinalo a fine test."""
    monkeypatch.setattr(config, "DEFAULT_THEME", config.DEFAULT_THEME)


def test_save_default_theme_writes_only_that_key(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "CACHE_EXPIRATION=3600\nDEFAULT_THEME=chiaro\n", encoding="utf-8"
    )
    monkeypatch.setattr(config, "DOTENV_PATH", env_file)

    config.save_default_theme("scuro")

    values = dotenv_values(env_file)
    assert values["DEFAULT_THEME"] == "scuro"
    assert values["CACHE_EXPIRATION"] == "3600"
    assert config.DEFAULT_THEME == "scuro"


def test_save_default_theme_creates_file_if_missing(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    monkeypatch.setattr(config, "DOTENV_PATH", env_file)

    config.save_default_theme("colorato")

    assert env_file.exists()
    assert dotenv_values(env_file)["DEFAULT_THEME"] == "colorato"


@pytest.mark.parametrize("raw", ["", "abc", "0", "-5"])
def test_env_number_falls_back_to_default_when_invalid(monkeypatch, raw):
    monkeypatch.setenv("WINDOW_WIDTH", raw)

    assert config._env_number("WINDOW_WIDTH", 1100, minimum=1) == 1100


def test_env_number_reads_valid_value(monkeypatch):
    monkeypatch.setenv("BACKOFF_FACTOR", "0.5")

    assert config._env_number("BACKOFF_FACTOR", 0.3, cast=float) == 0.5
