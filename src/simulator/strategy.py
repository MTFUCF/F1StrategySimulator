"""Race simulation engine.

Given a strategy (starting compound, pit stop laps and compound choices),
simulates an entire race lap-by-lap, calculating predicted lap times
based on tire degradation, fuel load, weather conditions, track temperature,
and realistic driver variability (small random errors each lap).
"""

import logging
import random

from src.config import DEFAULT_FUEL_EFFECT_SECONDS_PER_KG, MAX_FUEL_LOAD_KG
from src.data.cars import get_car
from src.models.schemas import (
    CarPerformance,
    LapResult,
    StrategyRequest,
    StrategyResult,
    TireCompound,
    WeatherCondition,
)
from src.simulator.tire_model import (
    get_tire_degradation,
    get_track_temp_multiplier,
    get_weather_penalty,
)

logger = logging.getLogger(__name__)


def simulate_strategy(request: StrategyRequest) -> StrategyResult:
    """Run a full race simulation for a given strategy.

    The simulation models six key factors that affect lap time:
    1. Tire degradation — tires lose grip over time, getting slower
    2. Fuel effect — car gets lighter (faster) as fuel burns off
    3. Weather — wrong tire/weather combo incurs large penalties
    4. Track temperature — hot tracks amplify tire degradation
    5. Driver variability — small random errors each lap (no driver is a robot)
    6. Car performance — power, aero, tire management, weight differences

    Args:
        request: The strategy parameters including pit stops, compounds, fuel, weather.

    Returns:
        A StrategyResult with lap-by-lap breakdown and total race time.
    """
    laps: list[LapResult] = []
    cumulative = 0.0

    # Seed RNG for reproducible results when requested
    rng = random.Random(request.random_seed)

    # Build a map of pit laps to the compound to switch to
    pit_map: dict[int, TireCompound] = {ps.lap: ps.compound for ps in request.pit_stops}

    current_compound = request.starting_compound
    tire_age = 0
    fuel_remaining = min(request.fuel_load_kg, MAX_FUEL_LOAD_KG)
    fuel_per_lap = fuel_remaining / request.total_laps if request.total_laps > 0 else 0

    # Track temperature effect on tire life
    temp_multiplier = get_track_temp_multiplier(request.track_temperature)

    # Resolve car performance profile
    car = get_car(request.car_id) if request.car_id else None
    car_lap_delta = _car_performance_delta(car) if car else 0.0
    tire_mgmt_factor = car.tire_management_factor if car else 1.0
    pit_crew_delta = car.pit_crew_delta if car else 0.0

    logger.info(
        "Simulating %d-lap race | Start: %s | Pit stops: %d | Weather: %s | "
        "Track temp: %.1f°C (deg x%.2f) | Driver consistency: ±%.2fs | Car: %s",
        request.total_laps,
        current_compound.value,
        len(request.pit_stops),
        request.weather.value,
        request.track_temperature,
        temp_multiplier,
        request.driver_consistency,
        car.team if car else "Generic",
    )

    for lap_num in range(1, request.total_laps + 1):
        is_pit_lap = lap_num in pit_map

        # Handle pit stop — reset tire age and switch compound
        if is_pit_lap:
            current_compound = pit_map[lap_num]
            tire_age = 0
            logger.debug("Lap %d: PIT STOP -> %s", lap_num, current_compound.value)

        tire_age += 1

        # Calculate time deltas
        raw_tire_deg = get_tire_degradation(current_compound, tire_age)
        tire_deg = raw_tire_deg * temp_multiplier * tire_mgmt_factor
        fuel_delta = _fuel_effect(fuel_remaining, request.fuel_load_kg)
        weather_delta = get_weather_penalty(current_compound, request.weather)

        # Driver variability — small random error per lap
        driver_error = _driver_error(rng, request.driver_consistency)

        # Predicted lap time (car_lap_delta bakes in power, aero, weight)
        lap_time = (request.base_lap_time + car_lap_delta
                    + tire_deg + fuel_delta + weather_delta + driver_error)
        if is_pit_lap:
            lap_time += request.pit_stop_time_loss + pit_crew_delta

        cumulative += lap_time

        laps.append(
            LapResult(
                lap=lap_num,
                compound=current_compound,
                tire_age=tire_age,
                fuel_load_kg=round(fuel_remaining, 2),
                tire_deg_delta=round(tire_deg, 4),
                fuel_delta=round(fuel_delta, 4),
                weather_delta=round(weather_delta, 4),
                track_temp_multiplier=round(temp_multiplier, 4),
                driver_error_delta=round(driver_error, 4),
                car_performance_delta=round(car_lap_delta, 4),
                predicted_lap_time=round(lap_time, 3),
                cumulative_time=round(cumulative, 3),
                is_pit_lap=is_pit_lap,
            )
        )

        # Burn fuel
        fuel_remaining = max(0.0, fuel_remaining - fuel_per_lap)

    summary = _build_summary(request, laps)
    logger.info("Simulation complete. Total time: %.3fs", cumulative)

    return StrategyResult(
        total_time=round(cumulative, 3),
        total_laps=request.total_laps,
        pit_stop_count=len(request.pit_stops),
        laps=laps,
        summary=summary,
    )


def _fuel_effect(current_fuel_kg: float, max_fuel_kg: float) -> float:
    """Calculate fuel weight effect on lap time.

    A full fuel tank makes the car heavier and slower.
    As fuel burns off, lap times decrease. Returns a negative
    delta (time saved) as fuel gets lighter.
    """
    if max_fuel_kg <= 0:
        return 0.0
    # Full tank = 0 benefit, empty tank = max benefit
    fuel_fraction = current_fuel_kg / max_fuel_kg
    # At full fuel, penalty is ~3.85s (110kg * 0.035s/kg)
    max_penalty = max_fuel_kg * DEFAULT_FUEL_EFFECT_SECONDS_PER_KG
    return round(fuel_fraction * max_penalty, 4)


def _driver_error(rng: random.Random, consistency: float) -> float:
    """Generate a realistic per-lap driver error.

    Most laps are close to the ideal time but occasional bigger
    errors (lockups, running wide, traffic) cause outlying slow laps.
    Uses abs(gauss) so errors are always non-negative — drivers don't
    magically go faster than ideal pace.

    Args:
        rng: Seeded random generator for reproducibility.
        consistency: Standard deviation in seconds (0 = perfect robot).

    Returns:
        A non-negative time penalty in seconds.
    """
    if consistency <= 0:
        return 0.0
    error = abs(rng.gauss(0, consistency))
    # Cap large outliers at 3σ to keep results reasonable
    return min(error, consistency * 3)


def _car_performance_delta(car: CarPerformance) -> float:
    """Calculate the per-lap time delta from car performance factors.

    Combines power unit, aero, and weight into a single delta (seconds)
    vs a baseline (1.0) car. Negative = faster than baseline.

    The formula weights each factor and sums them:
    - Power unit: ±0.4s per 0.01 deviation from 1.0
    - Aero efficiency: ±0.35s per 0.01 deviation from 1.0
    - Weight: 0.035s per kg above/below minimum
    """
    power_delta = (car.power_unit_factor - 1.0) * 40.0    # ±0.4s per 0.01
    aero_delta = (car.aero_efficiency_factor - 1.0) * 35.0  # ±0.35s per 0.01
    weight_delta = car.weight_delta_kg * 0.035              # same as fuel effect
    return round(power_delta + aero_delta + weight_delta, 4)


def _build_summary(request: StrategyRequest, laps: list[LapResult]) -> str:
    """Generate a human-readable summary of the simulated strategy."""
    compounds_used = []
    current = request.starting_compound.value
    compounds_used.append(current)
    for ps in request.pit_stops:
        compounds_used.append(ps.compound.value)

    compound_str = " -> ".join(compounds_used)
    total = laps[-1].cumulative_time if laps else 0

    fastest_lap = min(laps, key=lambda l: l.predicted_lap_time if not l.is_pit_lap else float("inf"))
    slowest_lap = max(laps, key=lambda l: l.predicted_lap_time)

    minutes = int(total // 60)
    seconds = total % 60

    return (
        f"Strategy: {compound_str} | "
        f"{len(request.pit_stops)} stop(s) | "
        f"Total: {minutes}m {seconds:.3f}s | "
        f"Fastest lap: L{fastest_lap.lap} ({fastest_lap.predicted_lap_time:.3f}s) | "
        f"Slowest lap: L{slowest_lap.lap} ({slowest_lap.predicted_lap_time:.3f}s)"
    )
