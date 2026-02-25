import json
from pathlib import Path

from src.config import load_config


def test_load_config_default_values(tmp_path: Path):
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps({
        "osrm_host": "localhost",
        "map_center_lat": 35.681,
        "map_center_lng": 139.767,
        "map_zoom": 11,
    }))
    config = load_config(config_file)
    assert config.osrm_host == "localhost"
    assert config.map_center_lat == 35.681
    assert config.map_center_lng == 139.767
    assert config.map_zoom == 11


def test_osrm_base_url_derived_from_host(tmp_path: Path):
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps({
        "osrm_host": "localhost",
        "map_center_lat": 35.681,
        "map_center_lng": 139.767,
        "map_zoom": 11,
    }))
    config = load_config(config_file)
    assert config.osrm_base_url == "http://localhost:5000/route/v1/driving"


def test_osrm_base_url_with_custom_host(tmp_path: Path):
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps({
        "osrm_host": "192.168.1.100",
        "map_center_lat": 35.681,
        "map_center_lng": 139.767,
        "map_zoom": 11,
    }))
    config = load_config(config_file)
    assert config.osrm_base_url == "http://192.168.1.100:5000/route/v1/driving"


def test_osrm_base_url_with_fqdn(tmp_path: Path):
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps({
        "osrm_host": "osrm.example.com",
        "map_center_lat": 35.681,
        "map_center_lng": 139.767,
        "map_zoom": 11,
    }))
    config = load_config(config_file)
    assert config.osrm_base_url == "http://osrm.example.com:5000/route/v1/driving"


def _make_config(tmp_path: Path, host: str = "localhost", **ports) -> "AppConfig":
    data = {
        "osrm_host": host,
        "map_center_lat": 35.681,
        "map_center_lng": 139.767,
        "map_zoom": 11,
        **ports,
    }
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps(data))
    return load_config(config_file)


def test_car_base_url_derived_from_host(tmp_path: Path):
    config = _make_config(tmp_path)
    assert config.car_base_url == "http://localhost:5000/route/v1/driving"


def test_bike_base_url_derived_from_host(tmp_path: Path):
    config = _make_config(tmp_path)
    assert config.bike_base_url == "http://localhost:5001/route/v1/cycling"


def test_walk_base_url_derived_from_host(tmp_path: Path):
    config = _make_config(tmp_path)
    assert config.walk_base_url == "http://localhost:5002/route/v1/foot"


def test_car_base_url_with_custom_port(tmp_path: Path):
    config = _make_config(tmp_path, car_port=6000)
    assert config.car_base_url == "http://localhost:6000/route/v1/driving"


def test_bike_base_url_with_custom_port(tmp_path: Path):
    config = _make_config(tmp_path, bike_port=6001)
    assert config.bike_base_url == "http://localhost:6001/route/v1/cycling"


def test_walk_base_url_with_custom_port(tmp_path: Path):
    config = _make_config(tmp_path, walk_port=6002)
    assert config.walk_base_url == "http://localhost:6002/route/v1/foot"


def test_all_mode_urls_use_same_host(tmp_path: Path):
    config = _make_config(tmp_path, host="192.168.1.100")
    assert config.car_base_url.startswith("http://192.168.1.100:")
    assert config.bike_base_url.startswith("http://192.168.1.100:")
    assert config.walk_base_url.startswith("http://192.168.1.100:")
