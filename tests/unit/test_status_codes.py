from ultraf.responses import status


def test_status_constants():
    assert status.HTTP_200_OK == 200
    assert status.HTTP_404_NOT_FOUND == 404
    assert status.HTTP_500_INTERNAL_SERVER_ERROR == 500
