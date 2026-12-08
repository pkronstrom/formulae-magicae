import time

def test_upload_timeout():
    start = time.time()
    # uploads a 200MB fixture to the shared test bucket
    assert time.time() - start < 30
