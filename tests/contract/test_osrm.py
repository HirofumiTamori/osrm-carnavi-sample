"""OSRM Route Service v1 contract test.

Only runs when OSRM server is available at the configured host.
Skip with: pytest -m "not osrm"
"""

import httpx
import pytest

from src.config import load_config

config = load_config()

_TEST_COORDS = "/139.767,35.681;139.817,35.672"
_ROUTE_PARAMS = "?steps=true&geometries=geojson&overview=full"

OSRM_AVAILABLE = False
try:
    r = httpx.get(config.osrm_base_url + _TEST_COORDS, timeout=3)
    OSRM_AVAILABLE = r.status_code == 200
except Exception:
    pass

BIKE_AVAILABLE = False
try:
    r = httpx.get(config.bike_base_url + _TEST_COORDS, timeout=3)
    BIKE_AVAILABLE = r.status_code == 200
except Exception:
    pass

FOOT_AVAILABLE = False
try:
    r = httpx.get(config.walk_base_url + _TEST_COORDS, timeout=3)
    FOOT_AVAILABLE = r.status_code == 200
except Exception:
    pass


def _assert_valid_route_schema(data: dict) -> None:
    """Shared schema validation for OSRM route responses."""
    assert data["code"] == "Ok"
    assert "routes" in data
    assert len(data["routes"]) >= 1
    route = data["routes"][0]
    assert "geometry" in route
    assert route["geometry"]["type"] == "LineString"
    assert len(route["geometry"]["coordinates"]) > 0
    assert isinstance(route["distance"], (int, float))
    assert isinstance(route["duration"], (int, float))
    assert "legs" in route
    assert len(route["legs"]) >= 1
    leg = route["legs"][0]
    assert "steps" in leg
    assert len(leg["steps"]) >= 1
    step = leg["steps"][0]
    assert "maneuver" in step
    assert "type" in step["maneuver"]
    assert "location" in step["maneuver"]
    assert "name" in step
    assert "distance" in step
    assert "duration" in step


@pytest.mark.skipif(not OSRM_AVAILABLE, reason="OSRM server not available")
class TestOsrmContract:
    """Verify OSRM Route Service v1 response schema (car/driving)."""

    def _get_route(self):
        url = config.osrm_base_url + _TEST_COORDS + _ROUTE_PARAMS
        response = httpx.get(url, timeout=10)
        assert response.status_code == 200
        return response.json()

    def test_response_has_code_ok(self):
        data = self._get_route()
        assert data["code"] == "Ok"

    def test_response_has_routes(self):
        data = self._get_route()
        assert "routes" in data
        assert len(data["routes"]) >= 1

    def test_route_has_geometry(self):
        data = self._get_route()
        route = data["routes"][0]
        assert "geometry" in route
        assert route["geometry"]["type"] == "LineString"
        assert len(route["geometry"]["coordinates"]) > 0

    def test_route_has_distance_and_duration(self):
        data = self._get_route()
        route = data["routes"][0]
        assert "distance" in route
        assert "duration" in route
        assert isinstance(route["distance"], (int, float))
        assert isinstance(route["duration"], (int, float))

    def test_route_has_legs_with_steps(self):
        data = self._get_route()
        route = data["routes"][0]
        assert "legs" in route
        assert len(route["legs"]) >= 1
        leg = route["legs"][0]
        assert "steps" in leg
        assert len(leg["steps"]) >= 1

    def test_step_has_maneuver(self):
        data = self._get_route()
        step = data["routes"][0]["legs"][0]["steps"][0]
        assert "maneuver" in step
        assert "type" in step["maneuver"]
        assert "location" in step["maneuver"]

    def test_step_has_name_and_distance(self):
        data = self._get_route()
        step = data["routes"][0]["legs"][0]["steps"][0]
        assert "name" in step
        assert "distance" in step
        assert "duration" in step


@pytest.mark.skipif(not BIKE_AVAILABLE, reason="Bike OSRM server not available")
class TestOsrmBikeContract:
    """Verify OSRM Route Service v1 response schema (bike/cycling)."""

    def _get_route(self):
        url = config.bike_base_url + _TEST_COORDS + _ROUTE_PARAMS
        response = httpx.get(url, timeout=10)
        assert response.status_code == 200
        return response.json()

    def test_response_schema(self):
        data = self._get_route()
        _assert_valid_route_schema(data)

    def test_cycling_url_contains_cycling_profile(self):
        assert "/route/v1/cycling" in config.bike_base_url

    def test_bike_route_is_reachable(self):
        url = config.bike_base_url + _TEST_COORDS
        response = httpx.get(url, timeout=10)
        assert response.status_code == 200


@pytest.mark.skipif(not FOOT_AVAILABLE, reason="Foot OSRM server not available")
class TestOsrmFootContract:
    """Verify OSRM Route Service v1 response schema (foot/walking)."""

    def _get_route(self):
        url = config.walk_base_url + _TEST_COORDS + _ROUTE_PARAMS
        response = httpx.get(url, timeout=10)
        assert response.status_code == 200
        return response.json()

    def test_response_schema(self):
        data = self._get_route()
        _assert_valid_route_schema(data)

    def test_foot_url_contains_foot_profile(self):
        assert "/route/v1/foot" in config.walk_base_url

    def test_foot_route_is_reachable(self):
        url = config.walk_base_url + _TEST_COORDS
        response = httpx.get(url, timeout=10)
        assert response.status_code == 200
