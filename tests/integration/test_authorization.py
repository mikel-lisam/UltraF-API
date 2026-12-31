from ultraf.security import AuthorizationPolicy, User


def test_roles():
    policy = AuthorizationPolicy(required_roles={"admin"})
    assert policy.check(User("1", roles={"admin"}))
    assert not policy.check(User("2", roles={"user"}))
