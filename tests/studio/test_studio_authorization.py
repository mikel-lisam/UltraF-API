from ultraf.security import User
from ultraf.studio.authorization import StudioAuthorizer


def test_authorizer():
    authorizer = StudioAuthorizer()
    assert authorizer.authorize(User("1", roles={"admin"}), "admin")
    assert not authorizer.authorize(User("1", roles={"user"}), "admin")
