"""Tests for the tire degradation model."""

import pytest

from src.models.schemas import TireCompound, WeatherCondition
from src.simulator.tire_model import (
    DEFAULT_PROFILES,
    get_tire_degradation,
    get_track_temp_multiplier,
    get_weather_penalty,
)


class TestGetTireDegradation:
    """Tests for tire degradation calculations."""

    def test_fresh_tire_returns_base_delta(self):
        """A brand-new tire (age 0) should return only the base delta."""
        result = get_tire_degradation(TireCompound.SOFT, tire_age=0)
        assert result == 0.0  # Soft base delta is 0

        result = get_tire_degradation(TireCompound.MEDIUM, tire_age=0)
        assert result == 0.6  # Medium base delta

        result = get_tire_degradation(TireCompound.HARD, tire_age=0)
        assert result == 1.2  # Hard base delta

    def test_degradation_increases_with_age(self):
        """Tire performance should degrade as laps increase."""
        deg_5 = get_tire_degradation(TireCompound.SOFT, tire_age=5)
        deg_10 = get_tire_degradation(TireCompound.SOFT, tire_age=10)
        deg_15 = get_tire_degradation(TireCompound.SOFT, tire_age=15)

        assert deg_5 < deg_10 < deg_15

    def test_soft_degrades_faster_than_hard(self):
        """At the same tire age, soft should have more total degradation growth."""
        age = 10
        soft_deg = get_tire_degradation(TireCompound.SOFT, age) - 0.0  # subtract base
        hard_deg = get_tire_degradation(TireCompound.HARD, age) - 1.2  # subtract base

        assert soft_deg > hard_deg

    def test_cliff_effect_accelerates_degradation(self):
        """After the cliff lap, degradation should increase faster."""
        profile = DEFAULT_PROFILES[TireCompound.SOFT]
        pre_cliff = profile.cliff_lap - 1
        post_cliff = profile.cliff_lap + 1

        deg_pre = get_tire_degradation(TireCompound.SOFT, pre_cliff)
        deg_at = get_tire_degradation(TireCompound.SOFT, profile.cliff_lap)
        deg_post = get_tire_degradation(TireCompound.SOFT, post_cliff)

        # The jump from cliff to cliff+1 should be steeper than cliff-1 to cliff
        delta_before = deg_at - deg_pre
        delta_after = deg_post - deg_at
        assert delta_after > delta_before

    def test_returns_zero_for_unknown_compound(self):
        """Unknown compound not in profiles should return 0."""
        result = get_tire_degradation(TireCompound.SOFT, tire_age=5, profiles={})
        assert result == 0.0

    def test_result_is_rounded(self):
        """Results should be rounded to 4 decimal places."""
        result = get_tire_degradation(TireCompound.SOFT, tire_age=7)
        assert result == round(result, 4)


class TestGetWeatherPenalty:
    """Tests for weather/tire mismatch penalties."""

    def test_dry_slick_no_penalty(self):
        """Slick tires on dry track should have zero penalty."""
        assert get_weather_penalty(TireCompound.SOFT, WeatherCondition.DRY) == 0.0
        assert get_weather_penalty(TireCompound.MEDIUM, WeatherCondition.DRY) == 0.0
        assert get_weather_penalty(TireCompound.HARD, WeatherCondition.DRY) == 0.0

    def test_inters_on_dry_incur_penalty(self):
        """Intermediate tires on dry track should incur a penalty."""
        penalty = get_weather_penalty(TireCompound.INTERMEDIATE, WeatherCondition.DRY)
        assert penalty > 0

    def test_wets_on_dry_large_penalty(self):
        """Wet tires on dry track should have a large penalty."""
        penalty = get_weather_penalty(TireCompound.WET, WeatherCondition.DRY)
        assert penalty > 5.0

    def test_slicks_in_rain_penalized(self):
        """Slick tires in rain conditions should be penalized."""
        penalty = get_weather_penalty(TireCompound.SOFT, WeatherCondition.LIGHT_RAIN)
        assert penalty > 0

        heavy_penalty = get_weather_penalty(TireCompound.SOFT, WeatherCondition.HEAVY_RAIN)
        assert heavy_penalty > penalty  # Heavier rain = bigger mismatch

    def test_inters_in_light_rain_no_penalty(self):
        """Intermediate tires in light rain should be optimal (zero penalty)."""
        assert get_weather_penalty(TireCompound.INTERMEDIATE, WeatherCondition.LIGHT_RAIN) == 0.0

    def test_wets_in_heavy_rain_no_penalty(self):
        """Wet tires in heavy rain should be optimal (zero penalty)."""
        assert get_weather_penalty(TireCompound.WET, WeatherCondition.HEAVY_RAIN) == 0.0


class TestGetTrackTempMultiplier:
    """Tests for track temperature degradation multiplier."""

    def test_baseline_returns_one(self):
        """35°C baseline should return a 1.0 multiplier."""
        assert get_track_temp_multiplier(35.0) == 1.0

    def test_hot_track_increases_degradation(self):
        """Temperatures above baseline should return multiplier > 1."""
        result = get_track_temp_multiplier(50.0)
        assert result > 1.0

    def test_cold_track_decreases_degradation(self):
        """Temperatures below baseline should return multiplier < 1."""
        result = get_track_temp_multiplier(20.0)
        assert result < 1.0

    def test_clamp_lower_bound(self):
        """Extremely cold temps should clamp to 0.6."""
        result = get_track_temp_multiplier(-50.0)
        assert result == 0.6

    def test_clamp_upper_bound(self):
        """Extremely hot temps should clamp to 1.8."""
        result = get_track_temp_multiplier(200.0)
        assert result == 1.8
