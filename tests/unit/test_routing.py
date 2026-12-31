from ultraf.routing import Router


def test_path_parameters_and_methods():
    router = Router()
    @router.get("/users/{user_id:int}")
    def user(user_id):
        return user_id
    route, params = router.match("GET", "/users/42")
    assert route is not None
    assert params == {"user_id": 42}
    assert router.match("POST", "/users/42")[0] is None

def test_url_path_for():
    router = Router()
    router.add_route("/users/{id}", lambda: None, name="user")
    assert router.url_path_for("user", id=7) == "/users/7"
