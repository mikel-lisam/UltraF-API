from ultraf import Application, HTTPException
from ultraf.exceptions import UltraFException


class PaymentRequired(UltraFException):
    status_code = 402

app = Application(title="Custom exceptions example", debug=True)

@app.get("/payment")
def payment():
    raise PaymentRequired("A paid plan is required", plan="pro")

@app.get("/missing")
def missing():
    raise HTTPException(404, "This resource does not exist")

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
