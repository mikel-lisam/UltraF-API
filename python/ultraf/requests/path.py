"""Path parameter helpers."""
def get_path_param(request, name: str, default=None):
    return request.path_params.get(name, default)
