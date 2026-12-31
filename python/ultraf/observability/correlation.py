import uuid


def new_correlation_id() -> str:
    return uuid.uuid4().hex

def get_correlation_id(request=None) -> str:
    if request is not None:
        header = request.headers.get("x-correlation-id")
        if header:
            return str(header)
        return str(request.state.setdefault("correlation_id", new_correlation_id()))
    return new_correlation_id()
