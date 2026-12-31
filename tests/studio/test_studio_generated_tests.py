from ultraf.studio.testing.generated_tests import generate_test


def test_generate_test():
    test = generate_test({"method": "GET", "url": "/"})
    assert test.request["url"] == "/"
    assert test.assertions[0].expected == 200
