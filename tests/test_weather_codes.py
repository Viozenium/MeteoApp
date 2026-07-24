from data.weather_codes import describe_weather


def test_known_code_returns_description_and_icon():
    desc, icon = describe_weather(0)
    assert desc == "Sereno"
    assert icon == "☀️"


def test_unknown_code_returns_fallback():
    assert describe_weather(9999) == ("Sconosciuto", "❓")


def test_missing_code_returns_fallback():
    assert describe_weather(None) == ("Sconosciuto", "❓")
