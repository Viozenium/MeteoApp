"""Test per il salvataggio del tema in .env (core.config.save_default_theme)."""

from dotenv import dotenv_values

import core.config as config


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
