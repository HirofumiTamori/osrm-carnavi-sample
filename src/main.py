from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.config import load_config

app = FastAPI(title="OSRM CarNavi Sample")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

templates_dir = Path(__file__).parent / "templates"
static_dir = Path(__file__).parent / "static"

templates = Jinja2Templates(directory=str(templates_dir))

if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

config = load_config()


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "car_base_url": config.car_base_url,
            "bike_base_url": config.bike_base_url,
            "walk_base_url": config.walk_base_url,
            "map_center_lat": config.map_center_lat,
            "map_center_lng": config.map_center_lng,
            "map_zoom": config.map_zoom,
        },
    )


@app.get("/config")
async def get_config():
    return {
        "car_base_url": config.car_base_url,
        "bike_base_url": config.bike_base_url,
        "walk_base_url": config.walk_base_url,
        "map_center": [config.map_center_lat, config.map_center_lng],
        "map_zoom": config.map_zoom,
    }
