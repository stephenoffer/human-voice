The flaky upload test is fixed. `pytest -q` passes. I did not run the integration suite, which needs S3 credentials.

`test_upload_retries` in `tests/test_upload.py` failed when the tests ran in parallel under pytest-xdist. Several of them wrote to one shared directory, `/tmp/upload-cache`, at the same time. Each test now gets its own directory from the `tmp_path` fixture. With the race gone I removed the `@pytest.mark.flaky(reruns=3)` decorator. The changes are small and backward compatible.

What ran:

- `pytest tests/test_upload.py -n 8 --count 50`: 400 passed
- `pytest -q`: 1,212 passed, 3 skipped

One thing I left alone: `client/retry.py` catches `KeyboardInterrupt` inside its retry loop. That may be a bug. Tell me whether to fix it here or in a separate change.
