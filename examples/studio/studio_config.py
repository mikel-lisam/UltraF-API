from ultraf.studio import StudioConfig

studio_config = StudioConfig(
    storage_path=":memory:",
    authentication_required=False,
    allowed_origins=["http://localhost:5173"],
)
