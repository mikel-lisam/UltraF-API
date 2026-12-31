"""Optional Pydantic compatibility integration."""
def to_ultraf_model(model):
    from ..models import BaseModel
    if issubclass(model, BaseModel):
        return model
    annotations = getattr(model, "__annotations__", {})
    return type(model.__name__, (BaseModel,), {"__annotations__": annotations})

def is_available() -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec("pydantic") is not None
    except ImportError:
        return False
