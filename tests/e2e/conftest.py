import socket
import subprocess
import sys
import time

import httpx
import pytest

TEST_PORT = 8111
TEST_BASE_URL = f"http://127.0.0.1:{TEST_PORT}"
OSRM_HOST = "43.3.240.70"
OSRM_PORT = 5000


def _is_osrm_available() -> bool:
    """Check if the OSRM server is reachable."""
    try:
        with httpx.Client(timeout=5) as client:
            resp = client.get(
                f"http://{OSRM_HOST}:{OSRM_PORT}/route/v1/driving/"
                "139.7671,35.6812;139.7454,35.6586"
            )
            return resp.status_code == 200
    except (httpx.ConnectError, httpx.TimeoutException, OSError):
        return False


def _wait_for_server(url: str, timeout: float = 10) -> bool:
    """Wait until the server responds."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with httpx.Client(timeout=2) as client:
                resp = client.get(url)
                if resp.status_code == 200:
                    return True
        except (httpx.ConnectError, httpx.TimeoutException, OSError):
            pass
        time.sleep(0.3)
    return False


@pytest.fixture(scope="session")
def base_url():
    """Start the FastAPI server for E2E tests and return its base URL."""
    if not _is_osrm_available():
        pytest.skip("OSRM server is not reachable — skipping E2E tests")

    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "src.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(TEST_PORT),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if not _wait_for_server(TEST_BASE_URL):
        proc.terminate()
        proc.wait()
        pytest.fail("Test server failed to start")

    yield TEST_BASE_URL

    proc.terminate()
    proc.wait()
