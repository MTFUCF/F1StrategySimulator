"""Client for the OpenF1 public API (https://openf1.org).

Fetches live and historical F1 data including sessions, drivers,
lap times, pit stops, stints, and weather.
"""

import logging
from typing import Any

import httpx

from src.config import OPENF1_BASE_URL
from src.models.schemas import (
    Driver,
    Session,
    LapData,
    PitStop,
    Stint,
    TireCompound,
)

logger = logging.getLogger(__name__)


class OpenF1Client:
    """Async HTTP client for the OpenF1 REST API."""

    def __init__(self, base_url: str = OPENF1_BASE_URL, timeout: float = 30.0):
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    async def _get(self, endpoint: str, params: dict[str, Any] | None = None) -> list[dict]:
        """Execute a GET request and return the JSON response list."""
        url = f"{self._base_url}/{endpoint}"
        logger.info("OpenF1 request: GET %s params=%s", url, params)
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            logger.info("OpenF1 response: %d records", len(data) if isinstance(data, list) else 1)
            return data if isinstance(data, list) else [data]

    # --- Sessions ---

    async def get_sessions(self, year: int | None = None, session_type: str | None = None) -> list[Session]:
        """Fetch sessions, optionally filtered by year and type (Race, Qualifying, etc.)."""
        params: dict[str, Any] = {}
        if year:
            params["year"] = year
        if session_type:
            params["session_type"] = session_type
        raw = await self._get("sessions", params)
        return [
            Session(
                session_key=s.get("session_key", 0),
                session_name=s.get("session_name", ""),
                session_type=s.get("session_type", ""),
                circuit_short_name=s.get("circuit_short_name", ""),
                country_name=s.get("country_name", ""),
                year=s.get("year", 0),
                date_start=s.get("date_start", ""),
            )
            for s in raw
        ]

    async def get_race_sessions(self, year: int) -> list[Session]:
        """Fetch only race sessions for a given year."""
        return await self.get_sessions(year=year, session_type="Race")

    # --- Drivers ---

    async def get_drivers(self, session_key: int) -> list[Driver]:
        """Fetch drivers that participated in a given session."""
        raw = await self._get("drivers", {"session_key": session_key})
        seen = set()
        drivers = []
        for d in raw:
            num = d.get("driver_number")
            if num and num not in seen:
                seen.add(num)
                drivers.append(
                    Driver(
                        driver_number=num,
                        first_name=d.get("first_name", ""),
                        last_name=d.get("last_name", ""),
                        team_name=d.get("team_name", ""),
                        name_acronym=d.get("name_acronym", ""),
                    )
                )
        return sorted(drivers, key=lambda d: d.driver_number)

    # --- Laps ---

    async def get_laps(
        self, session_key: int, driver_number: int | None = None
    ) -> list[LapData]:
        """Fetch lap data for a session, optionally filtered by driver."""
        params: dict[str, Any] = {"session_key": session_key}
        if driver_number:
            params["driver_number"] = driver_number
        raw = await self._get("laps", params)
        return [
            LapData(
                driver_number=lap.get("driver_number", 0),
                lap_number=lap.get("lap_number", 0),
                lap_duration=lap.get("lap_duration"),
                sector_1_duration=lap.get("duration_sector_1"),
                sector_2_duration=lap.get("duration_sector_2"),
                sector_3_duration=lap.get("duration_sector_3"),
                is_pit_out_lap=lap.get("is_pit_out_lap", False),
            )
            for lap in raw
            if lap.get("lap_number")
        ]

    # --- Pit Stops ---

    async def get_pit_stops(self, session_key: int, driver_number: int | None = None) -> list[PitStop]:
        """Fetch pit stop data for a session."""
        params: dict[str, Any] = {"session_key": session_key}
        if driver_number:
            params["driver_number"] = driver_number
        raw = await self._get("pit", params)
        return [
            PitStop(
                driver_number=p.get("driver_number", 0),
                lap_number=p.get("lap_number", 0),
                pit_duration=p.get("pit_duration"),
            )
            for p in raw
        ]

    # --- Stints ---

    async def get_stints(self, session_key: int, driver_number: int | None = None) -> list[Stint]:
        """Fetch stint (tire compound usage) data."""
        params: dict[str, Any] = {"session_key": session_key}
        if driver_number:
            params["driver_number"] = driver_number
        raw = await self._get("stints", params)
        return [
            Stint(
                driver_number=st.get("driver_number", 0),
                stint_number=st.get("stint_number", 0),
                compound=_parse_compound(st.get("compound", "UNKNOWN")),
                lap_start=st.get("lap_start", 0),
                lap_end=st.get("lap_end", 0),
                tire_age_at_start=st.get("tyre_age_at_start", 0),
            )
            for st in raw
        ]

    # --- Weather ---

    async def get_weather(self, session_key: int) -> list[dict]:
        """Fetch weather samples for a session."""
        return await self._get("weather", {"session_key": session_key})


def _parse_compound(value: str) -> TireCompound:
    """Safely parse a compound string into the TireCompound enum."""
    mapping = {
        "SOFT": TireCompound.SOFT,
        "MEDIUM": TireCompound.MEDIUM,
        "HARD": TireCompound.HARD,
        "INTERMEDIATE": TireCompound.INTERMEDIATE,
        "WET": TireCompound.WET,
    }
    return mapping.get(value.upper(), TireCompound.MEDIUM)
