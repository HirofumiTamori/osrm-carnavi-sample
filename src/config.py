import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class AppConfig:
    osrm_host: str
    car_port: int
    bike_port: int
    walk_port: int
    map_center_lat: float
    map_center_lng: float
    map_zoom: int

    @property
    def car_base_url(self) -> str:
        return f"http://{self.osrm_host}:{self.car_port}/route/v1/driving"

    @property
    def bike_base_url(self) -> str:
        return f"http://{self.osrm_host}:{self.bike_port}/route/v1/cycling"

    @property
    def walk_base_url(self) -> str:
        return f"http://{self.osrm_host}:{self.walk_port}/route/v1/foot"

    @property
    def osrm_base_url(self) -> str:
        """後方互換性のため car_base_url を返す。"""
        return self.car_base_url


def load_config(config_path: Path | None = None) -> AppConfig:
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config.json"
    with open(config_path) as f:
        data = json.load(f)
    return AppConfig(
        osrm_host=data["osrm_host"],
        car_port=data.get("car_port", 5000),
        bike_port=data.get("bike_port", 5001),
        walk_port=data.get("walk_port", 5002),
        map_center_lat=data["map_center_lat"],
        map_center_lng=data["map_center_lng"],
        map_zoom=data["map_zoom"],
    )
