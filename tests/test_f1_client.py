"""Tests for the OpenF1 API client."""

import pytest
import httpx
from unittest.mock import AsyncMock, patch

from src.data.f1_client import OpenF1Client, _parse_compound
from src.models.schemas import TireCompound


class TestParseCompound:
    """Tests for compound string parsing."""

    def test_known_compounds(self):
        assert _parse_compound("SOFT") == TireCompound.SOFT
        assert _parse_compound("MEDIUM") == TireCompound.MEDIUM
        assert _parse_compound("HARD") == TireCompound.HARD
        assert _parse_compound("INTERMEDIATE") == TireCompound.INTERMEDIATE
        assert _parse_compound("WET") == TireCompound.WET

    def test_case_insensitive(self):
        assert _parse_compound("soft") == TireCompound.SOFT
        assert _parse_compound("Hard") == TireCompound.HARD

    def test_unknown_defaults_to_medium(self):
        assert _parse_compound("UNKNOWN") == TireCompound.MEDIUM
        assert _parse_compound("") == TireCompound.MEDIUM


class TestOpenF1Client:
    """Tests for OpenF1Client using mocked HTTP responses."""

    @pytest.fixture
    def client(self):
        return OpenF1Client(base_url="https://api.openf1.org/v1")

    @pytest.mark.asyncio
    async def test_get_sessions(self, client):
        """Should parse session data from API response."""
        mock_data = [
            {
                "session_key": 9999,
                "session_name": "Race",
                "session_type": "Race",
                "circuit_short_name": "Silverstone",
                "country_name": "Great Britain",
                "year": 2024,
                "date_start": "2024-07-07T14:00:00",
            }
        ]

        with patch.object(client, "_get", new_callable=AsyncMock, return_value=mock_data):
            sessions = await client.get_sessions(year=2024, session_type="Race")

        assert len(sessions) == 1
        assert sessions[0].session_key == 9999
        assert sessions[0].circuit_short_name == "Silverstone"

    @pytest.mark.asyncio
    async def test_get_drivers_deduplicates(self, client):
        """Drivers endpoint should deduplicate by driver_number."""
        mock_data = [
            {"driver_number": 1, "first_name": "Max", "last_name": "Verstappen", "team_name": "Red Bull", "name_acronym": "VER"},
            {"driver_number": 1, "first_name": "Max", "last_name": "Verstappen", "team_name": "Red Bull", "name_acronym": "VER"},
            {"driver_number": 44, "first_name": "Lewis", "last_name": "Hamilton", "team_name": "Mercedes", "name_acronym": "HAM"},
        ]

        with patch.object(client, "_get", new_callable=AsyncMock, return_value=mock_data):
            drivers = await client.get_drivers(session_key=9999)

        assert len(drivers) == 2

    @pytest.mark.asyncio
    async def test_get_stints(self, client):
        """Should parse stint data correctly."""
        mock_data = [
            {
                "driver_number": 1,
                "stint_number": 1,
                "compound": "SOFT",
                "lap_start": 1,
                "lap_end": 18,
                "tyre_age_at_start": 0,
            }
        ]

        with patch.object(client, "_get", new_callable=AsyncMock, return_value=mock_data):
            stints = await client.get_stints(session_key=9999)

        assert len(stints) == 1
        assert stints[0].compound == TireCompound.SOFT
        assert stints[0].lap_start == 1
        assert stints[0].lap_end == 18
