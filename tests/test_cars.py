"""Tests for the F1 car/team performance data module."""

import pytest

from src.data.cars import CARS, get_all_cars, get_car


class TestGetAllCars:
    """Tests for get_all_cars()."""

    def test_returns_list(self):
        """Should return a list of CarPerformance objects."""
        cars = get_all_cars()
        assert isinstance(cars, list)
        assert len(cars) == len(CARS)

    def test_sorted_by_team_name(self):
        """Cars should be returned sorted by team name."""
        cars = get_all_cars()
        teams = [c.team for c in cars]
        assert teams == sorted(teams)


class TestGetCar:
    """Tests for get_car()."""

    def test_valid_car_id(self):
        """Should return CarPerformance for a known car."""
        car = get_car("red_bull")
        assert car is not None
        assert car.id == "red_bull"
        assert car.team == "Red Bull Racing"

    def test_invalid_car_id(self):
        """Should return None for an unknown car."""
        assert get_car("nonexistent") is None

    def test_all_cars_have_required_fields(self):
        """Every car should have valid performance factors."""
        for car_id, car in CARS.items():
            assert car.id == car_id
            assert car.power_unit_factor > 0, f"{car_id} bad power factor"
            assert car.aero_efficiency_factor > 0, f"{car_id} bad aero factor"
            assert car.tire_management_factor > 0, f"{car_id} bad tire factor"
            assert len(car.color) > 0, f"{car_id} missing color"


class TestCarPerformanceBalance:
    """Sanity checks on car performance values."""

    def test_top_team_faster_than_backmarker(self):
        """Red Bull should have better factors than Kick Sauber."""
        rb = get_car("red_bull")
        ks = get_car("kick_sauber")
        assert rb.power_unit_factor < ks.power_unit_factor
        assert rb.aero_efficiency_factor < ks.aero_efficiency_factor
        assert rb.tire_management_factor < ks.tire_management_factor

    def test_factors_within_reasonable_range(self):
        """Performance factors should be within 0.8–1.2 of baseline."""
        for car in get_all_cars():
            assert 0.8 <= car.power_unit_factor <= 1.2, f"{car.id} power OOB"
            assert 0.8 <= car.aero_efficiency_factor <= 1.2, f"{car.id} aero OOB"
            assert 0.8 <= car.tire_management_factor <= 1.2, f"{car.id} tire OOB"
            assert -3.0 <= car.pit_crew_delta <= 3.0, f"{car.id} pit delta OOB"
            assert -5.0 <= car.weight_delta_kg <= 10.0, f"{car.id} weight OOB"
