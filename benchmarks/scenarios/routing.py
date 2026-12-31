from ultraf.routing import Router

router = Router()
router.add_route("/items/{item_id:int}", lambda item_id: item_id, methods=["GET"])

def run():
    return router.match("GET", "/items/42")
