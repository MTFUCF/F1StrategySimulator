"""FastAPI route definitions for the F1 Race Strategy Simulator."""

import logging

from fastapi import APIRouter, HTTPException, Query

from src.data.cars import get_all_cars, get_car
from src.data.f1_client import OpenF1Client
from src.data.tracks import get_all_tracks, get_track, get_track_map
from src.models.schemas import (
    StrategyComparisonRequest,
    StrategyRequest,
    StrategyResult,
)
from src.simulator.strategy import simulate_strategy

logger = logging.getLogger(__name__)
router = APIRouter()
f1_client = OpenF1Client()


# --- Live F1 Data Endpoints ---


@router.get("/api/sessions")
async def list_sessions(
    year: int = Query(default=2024, ge=2023, le=2026, description="Season year"),
):
    """List all race sessions for a given season."""
    try:
        sessions = await f1_client.get_race_sessions(year)
        return {"sessions": [s.model_dump() for s in sessions]}
    except Exception as e:
        logger.error("Failed to fetch sessions: %s", e)
        raise HTTPException(status_code=502, detail="Failed to fetch session data from OpenF1")


@router.get("/api/sessions/{session_key}/drivers")
async def list_drivers(session_key: int):
    """List drivers for a specific session."""
    try:
        drivers = await f1_client.get_drivers(session_key)
        return {"drivers": [d.model_dump() for d in drivers]}
    except Exception as e:
        logger.error("Failed to fetch drivers: %s", e)
        raise HTTPException(status_code=502, detail="Failed to fetch driver data from OpenF1")


@router.get("/api/sessions/{session_key}/laps")
async def list_laps(
    session_key: int,
    driver_number: int | None = Query(default=None, description="Filter by driver number"),
):
    """Get lap data for a session, optionally filtered by driver."""
    try:
        laps = await f1_client.get_laps(session_key, driver_number)
        return {"laps": [lap.model_dump() for lap in laps]}
    except Exception as e:
        logger.error("Failed to fetch laps: %s", e)
        raise HTTPException(status_code=502, detail="Failed to fetch lap data from OpenF1")


@router.get("/api/sessions/{session_key}/pit-stops")
async def list_pit_stops(
    session_key: int,
    driver_number: int | None = Query(default=None, description="Filter by driver number"),
):
    """Get pit stop data for a session."""
    try:
        pits = await f1_client.get_pit_stops(session_key, driver_number)
        return {"pit_stops": [p.model_dump() for p in pits]}
    except Exception as e:
        logger.error("Failed to fetch pit stops: %s", e)
        raise HTTPException(status_code=502, detail="Failed to fetch pit stop data from OpenF1")


@router.get("/api/sessions/{session_key}/stints")
async def list_stints(
    session_key: int,
    driver_number: int | None = Query(default=None, description="Filter by driver number"),
):
    """Get stint (tire usage) data for a session."""
    try:
        stints = await f1_client.get_stints(session_key, driver_number)
        return {"stints": [s.model_dump() for s in stints]}
    except Exception as e:
        logger.error("Failed to fetch stints: %s", e)
        raise HTTPException(status_code=502, detail="Failed to fetch stint data from OpenF1")


@router.get("/api/sessions/{session_key}/weather")
async def get_weather(session_key: int):
    """Get weather data for a session."""
    try:
        weather = await f1_client.get_weather(session_key)
        return {"weather": weather}
    except Exception as e:
        logger.error("Failed to fetch weather: %s", e)
        raise HTTPException(status_code=502, detail="Failed to fetch weather data from OpenF1")


# --- Strategy Simulation Endpoints ---


@router.get("/api/tracks")
async def list_tracks():
    """List all available tracks with their race parameters."""
    tracks = get_all_tracks()
    return {"tracks": [t.model_dump() for t in tracks]}


@router.get("/api/tracks/{track_id}")
async def get_track_detail(track_id: str):
    """Get a specific track's details and map coordinates."""
    track = get_track(track_id)
    if not track:
        raise HTTPException(status_code=404, detail=f"Track '{track_id}' not found")
    track_map = get_track_map(track_id)
    return {
        "track": track.model_dump(),
        "map_coordinates": track_map,
    }


@router.get("/api/cars")
async def list_cars():
    """List all available cars with their performance profiles."""
    cars = get_all_cars()
    return {"cars": [c.model_dump() for c in cars]}


@router.get("/api/cars/{car_id}")
async def get_car_detail(car_id: str):
    """Get a specific car's performance profile."""
    car = get_car(car_id)
    if not car:
        raise HTTPException(status_code=404, detail=f"Car '{car_id}' not found")
    return {"car": car.model_dump()}


@router.post("/api/simulate", response_model=StrategyResult)
async def simulate(request: StrategyRequest):
    """Simulate a race strategy and return lap-by-lap predictions."""
    logger.info("Simulation request: %d laps, %d stops", request.total_laps, len(request.pit_stops))
    result = simulate_strategy(request)
    return result


@router.post("/api/compare")
async def compare_strategies(request: StrategyComparisonRequest):
    """Compare multiple strategies side by side."""
    if len(request.strategies) != len(request.labels):
        raise HTTPException(
            status_code=400,
            detail="Number of strategies must match number of labels",
        )

    results = []
    for strategy, label in zip(request.strategies, request.labels):
        result = simulate_strategy(strategy)
        results.append({
            "label": label,
            "total_time": result.total_time,
            "pit_stop_count": result.pit_stop_count,
            "summary": result.summary,
            "laps": [lap.model_dump() for lap in result.laps],
        })

    # Sort by total time (fastest first)
    results.sort(key=lambda r: r["total_time"])

    # Add delta to fastest
    if results:
        fastest = results[0]["total_time"]
        for r in results:
            r["delta_to_fastest"] = round(r["total_time"] - fastest, 3)

    return {"comparison": results}
