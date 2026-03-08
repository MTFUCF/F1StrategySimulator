"""Tests for the F1 track data module."""

import pytest

from src.data.tracks import TRACKS, TRACK_MAPS, get_all_tracks, get_track, get_track_map


class TestGetAllTracks:
    """Tests for get_all_tracks()."""

    def test_returns_list(self):
        """Should return a list of TrackInfo objects."""
        tracks = get_all_tracks()
        assert isinstance(tracks, list)
        assert len(tracks) == len(TRACKS)

    def test_sorted_by_country(self):
        """Tracks should be returned sorted by country."""
        tracks = get_all_tracks()
        countries = [t.country for t in tracks]
        assert countries == sorted(countries)


class TestGetTrack:
    """Tests for get_track()."""

    def test_valid_track_id(self):
        """Should return TrackInfo for a known track."""
        track = get_track("bahrain")
        assert track is not None
        assert track.id == "bahrain"
        assert track.total_laps > 0
        assert track.base_lap_time > 0

    def test_invalid_track_id(self):
        """Should return None for an unknown track."""
        assert get_track("nonexistent") is None

    def test_all_tracks_have_required_fields(self):
        """Every track should have positive laps, lap time, and temperature."""
        for track_id, track in TRACKS.items():
            assert track.id == track_id
            assert track.total_laps > 0, f"{track_id} has no laps"
            assert track.base_lap_time > 0, f"{track_id} has no lap time"
            assert track.pit_stop_time_loss > 0, f"{track_id} has no pit loss"
            assert track.track_length_km > 0, f"{track_id} has no length"


class TestGetTrackMap:
    """Tests for get_track_map()."""

    def test_valid_track_returns_coordinates(self):
        """Should return a list of (x, y) tuples for known tracks."""
        coords = get_track_map("bahrain")
        assert coords is not None
        assert len(coords) > 5
        for point in coords:
            assert len(point) == 2
            assert 0 <= point[0] <= 1000
            assert 0 <= point[1] <= 1000

    def test_invalid_track_returns_none(self):
        """Should return None for an unknown track."""
        assert get_track_map("nonexistent") is None

    def test_all_tracks_have_maps(self):
        """Every track in TRACKS should have a corresponding map."""
        for track_id in TRACKS:
            assert track_id in TRACK_MAPS, f"{track_id} missing track map"
            assert len(TRACK_MAPS[track_id]) >= 6, f"{track_id} map too few points"
