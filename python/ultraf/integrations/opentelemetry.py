"""Optional OpenTelemetry integration."""
def is_available() -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec("opentelemetry") is not None
    except ImportError:
        return False

def instrument_app(app):
    return app
