"""Tire degradation model for F1 strategy simulation.

Models the performance characteristics of each tire compound
including grip level, degradation rate, and the 'cliff' effect
where tires suddenly lose performance after extended use.
"""

from src.models.schemas import TireCompound, TireDegradationProfile, WeatherCondition


# Realistic degradation profiles based on typical F1 2024 data
DEFAULT_PROFILES: dict[TireCompound, TireDegradationProfile] = {
    TireCompound.SOFT: TireDegradationProfile(
        compound=TireCompound.SOFT,
        base_lap_time_delta=0.0,
        degradation_per_lap=0.08,
        cliff_lap=18,
        cliff_multiplier=2.5,
    ),
    TireCompound.MEDIUM: TireDegradationProfile(
        compound=TireCompound.MEDIUM,
        base_lap_time_delta=0.6,
        degradation_per_lap=0.05,
        cliff_lap=28,
        cliff_multiplier=2.0,
    ),
    TireCompound.HARD: TireDegradationProfile(
        compound=TireCompound.HARD,
        base_lap_time_delta=1.2,
        degradation_per_lap=0.03,
        cliff_lap=40,
        cliff_multiplier=1.8,
    ),
    TireCompound.INTERMEDIATE: TireDegradationProfile(
        compound=TireCompound.INTERMEDIATE,
        base_lap_time_delta=2.0,
        degradation_per_lap=0.06,
        cliff_lap=30,
        cliff_multiplier=2.0,
    ),
    TireCompound.WET: TireDegradationProfile(
        compound=TireCompound.WET,
        base_lap_time_delta=4.0,
        degradation_per_lap=0.04,
        cliff_lap=35,
        cliff_multiplier=1.5,
    ),
}


def get_tire_degradation(
    compound: TireCompound,
    tire_age: int,
    profiles: dict[TireCompound, TireDegradationProfile] | None = None,
) -> float:
    """Calculate tire degradation delta for a given compound and tire age.

    Args:
        compound: The tire compound in use.
        tire_age: Number of laps completed on this set of tires.
        profiles: Optional custom degradation profiles. Uses defaults if not provided.

    Returns:
        Time penalty in seconds due to tire degradation.
    """
    active_profiles = DEFAULT_PROFILES if profiles is None else profiles
    p = active_profiles.get(compound)
    if p is None:
        return 0.0

    if tire_age <= 0:
        return p.base_lap_time_delta

    # Linear degradation up to the cliff
    if tire_age < p.cliff_lap:
        deg = p.base_lap_time_delta + (p.degradation_per_lap * tire_age)
    else:
        # Past the cliff — degradation accelerates
        pre_cliff = p.degradation_per_lap * p.cliff_lap
        post_cliff = p.degradation_per_lap * p.cliff_multiplier * (tire_age - p.cliff_lap)
        deg = p.base_lap_time_delta + pre_cliff + post_cliff

    return round(deg, 4)


def get_track_temp_multiplier(track_temperature: float) -> float:
    """Calculate a degradation multiplier based on track surface temperature.

    Track temperature has a significant effect on tire life:
    - Cold tracks (<25°C): tires last longer but take time to warm up
    - Moderate tracks (30-40°C): baseline degradation
    - Hot tracks (>45°C): tires overheat and degrade much faster

    Real examples:
    - Bahrain (50°C+): extreme deg, softs last ~12 laps
    - Silverstone (25°C): low deg, softs can go 22+ laps
    - Singapore night race (30°C): medium deg

    Args:
        track_temperature: Track surface temperature in °C.

    Returns:
        Multiplier applied to tire degradation (1.0 = baseline at 35°C).
    """
    baseline_temp = 35.0
    # Each degree above baseline adds 1.5% degradation
    # Each degree below baseline reduces degradation by 1.0%
    delta = track_temperature - baseline_temp
    if delta >= 0:
        multiplier = 1.0 + (delta * 0.015)
    else:
        multiplier = 1.0 + (delta * 0.010)

    # Clamp to reasonable bounds
    return round(max(0.6, min(multiplier, 1.8)), 4)


def get_weather_penalty(
    compound: TireCompound,
    weather: WeatherCondition,
) -> float:
    """Calculate time penalty for using the wrong tire in given weather.

    Using slick tires in rain or wet tires on a dry track incurs
    significant penalties. Returns seconds of penalty per lap.
    """
    slick_compounds = {TireCompound.SOFT, TireCompound.MEDIUM, TireCompound.HARD}
    is_slick = compound in slick_compounds

    if weather == WeatherCondition.DRY:
        if compound == TireCompound.INTERMEDIATE:
            return 3.5  # Inters on dry track — heavy penalty
        if compound == TireCompound.WET:
            return 7.0  # Full wets on dry — massive penalty
        return 0.0

    if weather == WeatherCondition.LIGHT_RAIN:
        if is_slick:
            return 5.0  # Slicks in rain — dangerous and slow
        if compound == TireCompound.INTERMEDIATE:
            return 0.0  # Inters are optimal
        return 1.5  # Full wets are slightly slow

    # HEAVY_RAIN
    if is_slick:
        return 12.0  # Slicks in heavy rain — extremely dangerous
    if compound == TireCompound.INTERMEDIATE:
        return 2.0  # Inters are marginal
    return 0.0  # Full wets are optimal
