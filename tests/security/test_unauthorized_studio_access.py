from ultraf.studio.access import AccessPolicy


def test_unauthenticated_access_denied():
    assert not AccessPolicy(authentication_required=True).can_access()
