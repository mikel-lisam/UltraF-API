from ultraf.configuration import Settings, validate_settings


def test_settings_from_overrides():
    settings = Settings.from_env(port=9000, debug=True)
    assert settings.port == 9000
    assert settings.debug is True
    assert validate_settings(settings) is settings
