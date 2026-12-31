"""OpenAPI version compatibility helpers."""
SUPPORTED_VERSIONS = {"3.0.3", "3.1.0"}

def normalize_version(version: str) -> str:
    if version not in SUPPORTED_VERSIONS:
        raise ValueError(f"Unsupported OpenAPI version: {version}")
    return version
