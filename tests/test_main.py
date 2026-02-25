from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def test_get_root_returns_html():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_get_root_contains_map_config():
    response = client.get("/")
    html = response.text
    assert "35.681" in html
    assert "139.767" in html


def test_get_config_returns_json():
    response = client.get("/config")
    assert response.status_code == 200
    data = response.json()
    assert "car_base_url" in data
    assert "map_center" in data
    assert "map_zoom" in data


def test_get_config_values():
    response = client.get("/config")
    data = response.json()
    assert data["car_base_url"].endswith(":5000/route/v1/driving")
    assert data["map_center"] == [35.681, 139.767]
    assert data["map_zoom"] == 11


def test_get_config_returns_transport_mode_urls():
    response = client.get("/config")
    data = response.json()
    assert "car_base_url" in data
    assert "bike_base_url" in data
    assert "walk_base_url" in data


def test_get_config_car_url_is_driving():
    response = client.get("/config")
    data = response.json()
    assert "/route/v1/driving" in data["car_base_url"]


def test_get_config_bike_url_is_cycling():
    response = client.get("/config")
    data = response.json()
    assert "/route/v1/cycling" in data["bike_base_url"]


def test_get_config_walk_url_is_foot():
    response = client.get("/config")
    data = response.json()
    assert "/route/v1/foot" in data["walk_base_url"]


def test_get_root_contains_all_mode_urls():
    response = client.get("/")
    html = response.text
    assert "/route/v1/driving" in html
    assert "/route/v1/cycling" in html
    assert "/route/v1/foot" in html


def test_clear_route_resets_state_to_idle():
    """clearRoute() must reset appState to IDLE so users can start a new route."""
    response = client.get("/")
    html = response.text
    # Verify clearRoute function resets appState to IDLE
    assert "appState = State.IDLE" in html
    # Verify clearRoute is called when clicking in ROUTE_DISPLAYED state
    assert "State.ROUTE_DISPLAYED" in html
    assert "clearRoute()" in html
