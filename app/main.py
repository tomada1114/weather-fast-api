from fastapi import FastAPI

from app.routers.weather import router as weather_router

app = FastAPI(title="FastAPI Weather API", version="0.1.0")
app.include_router(weather_router)
