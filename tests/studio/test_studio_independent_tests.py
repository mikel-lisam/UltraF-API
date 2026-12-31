from ultraf.studio.testing.independent_tests import independent_test


def test_independent_test():
    test = independent_test({"name": "one", "request": {"url": "/"}})
    assert test.name == "one"
