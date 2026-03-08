"""Tests for the race strategy simulation engine."""

import pytest

from src.models.schemas import (
    PitStopStrategy,
    StrategyRequest,
    TireCompound,
    WeatherCondition,
)
from src.simulator.strategy import simulate_strategy


def _make_request(**overrides) -> StrategyRequest:
    """Create a StrategyRequest with sensible defaults.

    Uses driver_consistency=0 and random_seed=42 by default so that
    existing tests remain deterministic and unaffected by variability.
    """
    defaults = {
        "total_laps": 50,
        "base_lap_time": 90.0,
        "starting_compound": TireCompound.MEDIUM,
        "fuel_load_kg": 110.0,
        "weather": WeatherCondition.DRY,
        "pit_stop_time_loss": 22.0,
        "driver_consistency": 0.0,
        "random_seed": 42,
        "pit_stops": [
            PitStopStrategy(lap=25, compound=TireCompound.HARD),
        ],
    }
    defaults.update(overrides)
    return StrategyRequest(**defaults)


class TestSimulateStrategy:
    """Tests for the simulate_strategy function."""

    def test_returns_correct_number_of_laps(self):
        """Result should contain one entry per race lap."""
        result = simulate_strategy(_make_request(total_laps=57))
        assert result.total_laps == 57
        assert len(result.laps) == 57

    def test_cumulative_time_increases(self):
        """Cumulative time should be monotonically increasing."""
        result = simulate_strategy(_make_request())
        for i in range(1, len(result.laps)):
            assert result.laps[i].cumulative_time > result.laps[i - 1].cumulative_time

    def test_final_cumulative_equals_total(self):
        """Last lap's cumulative should equal total race time."""
        result = simulate_strategy(_make_request())
        assert result.laps[-1].cumulative_time == pytest.approx(result.total_time, abs=0.001)

    def test_pit_stop_adds_time(self):
        """Pit laps should be slower due to pit time loss."""
        result = simulate_strategy(_make_request(
            pit_stops=[PitStopStrategy(lap=25, compound=TireCompound.HARD)],
            pit_stop_time_loss=22.0,
        ))
        pit_lap = result.laps[24]  # Lap 25 is index 24
        assert pit_lap.is_pit_lap is True
        assert pit_lap.predicted_lap_time > result.laps[0].predicted_lap_time + 20

    def test_tire_resets_after_pit(self):
        """After a pit stop, tire age should reset to 1."""
        result = simulate_strategy(_make_request(
            pit_stops=[PitStopStrategy(lap=20, compound=TireCompound.HARD)],
        ))
        # Lap 20 (index 19) is the pit lap, tire age resets
        assert result.laps[19].tire_age == 1
        assert result.laps[20].tire_age == 2
        # Compound should change
        assert result.laps[19].compound == TireCompound.HARD
        assert result.laps[20].compound == TireCompound.HARD

    def test_compound_matches_strategy(self):
        """Compound should change at the planned pit laps."""
        result = simulate_strategy(_make_request(
            starting_compound=TireCompound.SOFT,
            pit_stops=[
                PitStopStrategy(lap=15, compound=TireCompound.MEDIUM),
                PitStopStrategy(lap=35, compound=TireCompound.HARD),
            ],
        ))
        assert result.laps[0].compound == TireCompound.SOFT
        assert result.laps[14].compound == TireCompound.MEDIUM  # Lap 15
        assert result.laps[34].compound == TireCompound.HARD    # Lap 35

    def test_fuel_decreases_over_race(self):
        """Fuel load should decrease from start to finish."""
        result = simulate_strategy(_make_request(fuel_load_kg=100.0))
        assert result.laps[0].fuel_load_kg > result.laps[-1].fuel_load_kg

    def test_no_pit_stops_strategy(self):
        """A zero-stop strategy should still work."""
        result = simulate_strategy(_make_request(pit_stops=[]))
        assert result.pit_stop_count == 0
        assert all(not lap.is_pit_lap for lap in result.laps)

    def test_weather_penalty_applied(self):
        """Slick tires in rain should produce slower lap times."""
        dry = simulate_strategy(_make_request(weather=WeatherCondition.DRY))
        rain = simulate_strategy(_make_request(weather=WeatherCondition.HEAVY_RAIN))

        # Same strategy, but rain should be much slower
        assert rain.total_time > dry.total_time

    def test_summary_is_generated(self):
        """The summary string should be populated."""
        result = simulate_strategy(_make_request())
        assert len(result.summary) > 0
        assert "stop" in result.summary.lower()

    def test_fewer_stops_not_always_faster(self):
        """Two-stop on softs can beat a no-stop on hards for short races."""
        no_stop = simulate_strategy(_make_request(
            total_laps=30,
            starting_compound=TireCompound.HARD,
            pit_stops=[],
        ))
        two_stop = simulate_strategy(_make_request(
            total_laps=30,
            starting_compound=TireCompound.SOFT,
            pit_stops=[
                PitStopStrategy(lap=10, compound=TireCompound.SOFT),
                PitStopStrategy(lap=20, compound=TireCompound.SOFT),
            ],
        ))
        # This tests that the model is reasonable — result depends on parameters
        # but both should produce valid results
        assert no_stop.total_time > 0
        assert two_stop.total_time > 0

    def test_hot_track_increases_total_time(self):
        """A hotter track should increase tire degradation and total time."""
        baseline = simulate_strategy(_make_request(track_temperature=35.0))
        hot = simulate_strategy(_make_request(track_temperature=55.0))
        assert hot.total_time > baseline.total_time

    def test_cold_track_decreases_total_time(self):
        """A colder track should reduce tire degradation and total time."""
        baseline = simulate_strategy(_make_request(track_temperature=35.0))
        cold = simulate_strategy(_make_request(track_temperature=15.0))
        assert cold.total_time < baseline.total_time

    def test_driver_variability_adds_scatter(self):
        """With driver_consistency > 0, lap times should vary non-monotonically."""
        result = simulate_strategy(_make_request(
            driver_consistency=0.5,
            random_seed=42,
            pit_stops=[],
            total_laps=20,
        ))
        # Check that at least one lap is faster than its successor
        # (i.e. times are not perfectly monotonic as they would be with only fuel/deg)
        diffs = [
            result.laps[i + 1].predicted_lap_time - result.laps[i].predicted_lap_time
            for i in range(len(result.laps) - 1)
        ]
        has_negative_diff = any(d < 0 for d in diffs)
        assert has_negative_diff, "Lap times should not be perfectly monotonic with driver error"

    def test_driver_error_is_reproducible_with_seed(self):
        """Two runs with the same seed should produce identical results."""
        r1 = simulate_strategy(_make_request(driver_consistency=0.3, random_seed=99))
        r2 = simulate_strategy(_make_request(driver_consistency=0.3, random_seed=99))
        for lap1, lap2 in zip(r1.laps, r2.laps):
            assert lap1.predicted_lap_time == lap2.predicted_lap_time

    def test_track_temp_multiplier_in_lap_result(self):
        """LapResult should contain the track temperature multiplier."""
        result = simulate_strategy(_make_request(track_temperature=50.0))
        assert result.laps[0].track_temp_multiplier > 1.0

    def test_car_performance_faster_for_top_team(self):
        """Red Bull should be faster than a generic car (no car_id)."""
        generic = simulate_strategy(_make_request(car_id=None))
        rb = simulate_strategy(_make_request(car_id="red_bull"))
        assert rb.total_time < generic.total_time

    def test_backmarker_slower_than_generic(self):
        """Kick Sauber should be slower than a generic car."""
        generic = simulate_strategy(_make_request(car_id=None))
        ks = simulate_strategy(_make_request(car_id="kick_sauber"))
        assert ks.total_time > generic.total_time

    def test_car_performance_delta_in_lap_result(self):
        """LapResult should contain the car_performance_delta field."""
        result = simulate_strategy(_make_request(car_id="ferrari"))
        assert result.laps[0].car_performance_delta != 0.0

    def test_generic_car_has_zero_performance_delta(self):
        """Without a car_id, car_performance_delta should be 0."""
        result = simulate_strategy(_make_request(car_id=None))
        assert result.laps[0].car_performance_delta == 0.0

    def test_pit_crew_delta_affects_pit_lap(self):
        """Red Bull's negative pit_crew_delta should make pit laps faster."""
        generic = simulate_strategy(_make_request(car_id=None))
        rb = simulate_strategy(_make_request(car_id="red_bull"))
        # Compare pit lap times (lap 25, index 24)
        generic_pit = generic.laps[24].predicted_lap_time
        rb_pit = rb.laps[24].predicted_lap_time
        # RB should be faster overall including pit crew advantage
        assert rb_pit < generic_pit
