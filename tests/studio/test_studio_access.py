from ultraf.security import User
from ultraf.studio.access import AccessPolicy


def test_access_policy():
    policy = AccessPolicy(authentication_required=True)
    assert not policy.can_access()
    assert policy.can_access(User("1"))
