from ultraf import Application


def run():
    app = Application()
    @app.get("/")
    def index():
        return {"ok": True}
    return app
