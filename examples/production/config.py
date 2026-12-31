from ultraf.configuration import Settings

settings = Settings.from_env(
    app_name="ultraf-production",
    debug=False,
    host="0.0.0.0",
    port=8000,
)
