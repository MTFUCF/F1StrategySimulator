"""Pydantic data models for the F1 Race Strategy Simulator."""

from pydantic import BaseModel, Field
from enum import Enum


class TireCompound(str, Enum):
    """Available tire compounds in F1."""
    SOFT = "SOFT"
    MEDIUM = "MEDIUM"
    HARD = "HARD"
    INTERMEDIATE = "INTERMEDIATE"
    WET = "WET"


class WeatherCondition(str, Enum):
    """Track weather conditions."""
    DRY = "DRY"
    LIGHT_RAIN = "LIGHT_RAIN"
    HEAVY_RAIN = "HEAVY_RAIN"


class Driver(BaseModel):
    """F1 driver information."""
    driver_number: int
    first_name: str
    last_name: str
    team_name: str = ""
    name_acronym: str = ""


class Circuit(BaseModel):
    """F1 circuit information."""
    circuit_key: int = 0
    circuit_short_name: str
    country_name: str = ""


class Session(BaseModel):
    """F1 session (race, qualifying, practice)."""
    session_key: int
    session_name: str
    session_type: str = ""
    circuit_short_name: str = ""
    country_name: str = ""
    year: int = 0
    date_start: str = ""


class LapData(BaseModel):
    """Lap timing data for a driver."""
    driver_number: int
    lap_number: int
    lap_duration: float | None = None
    sector_1_duration: float | None = None
    sector_2_duration: float | None = None
    sector_3_duration: float | None = None
    is_pit_out_lap: bool = False


class PitStop(BaseModel):
    """Pit stop event."""
    driver_number: int
    lap_number: int
    pit_duration: float | None = None


class Stint(BaseModel):
    """A stint is a continuous run on one set of tires."""
    driver_number: int
    stint_number: int
    compound: TireCompound
    lap_start: int
    lap_end: int
    tire_age_at_start: int = 0


# --- Strategy Simulator Models ---

class TireDegradationProfile(BaseModel):
    """Degradation characteristics per compound."""
    compound: TireCompound
    base_lap_time_delta: float = Field(
        description="Time delta vs optimal (seconds). Soft=0, Med~+0.6, Hard~+1.2"
    )
    degradation_per_lap: float = Field(
        description="Seconds lost per lap due to tire wear"
    )
    cliff_lap: int = Field(
        description="Lap at which degradation accelerates sharply"
    )
    cliff_multiplier: float = Field(
        default=2.5,
        description="Multiplier applied to degradation after cliff lap"
    )


class PitStopStrategy(BaseModel):
    """A planned pit stop in a strategy."""
    lap: int = Field(description="Lap number to pit")
    compound: TireCompound = Field(description="Tire compound to switch to")


class StrategyRequest(BaseModel):
    """Input for a strategy simulation."""
    total_laps: int = Field(ge=1, le=100, description="Total race laps")
    base_lap_time: float = Field(
        ge=60.0, le=150.0,
        description="Base lap time in seconds (clean air, fresh tires, no fuel effect)"
    )
    pit_stops: list[PitStopStrategy] = Field(
        description="Ordered list of planned pit stops"
    )
    starting_compound: TireCompound = TireCompound.SOFT
    fuel_load_kg: float = Field(
        default=110.0, ge=0, le=110,
        description="Starting fuel load in kg"
    )
    weather: WeatherCondition = WeatherCondition.DRY
    pit_stop_time_loss: float = Field(
        default=22.0,
        description="Total time lost per pit stop (pit lane + stationary) in seconds"
    )
    track_temperature: float = Field(
        default=35.0, ge=10.0, le=65.0,
        description="Track surface temperature in °C. Higher temps increase tire degradation."
    )
    driver_consistency: float = Field(
        default=0.3, ge=0.0, le=1.5,
        description="Lap time variability in seconds (std dev). 0=robot, 0.3=good driver, 1.0+=error-prone."
    )
    random_seed: int | None = Field(
        default=None,
        description="Seed for reproducible variability. None=truly random."
    )
    car_id: str | None = Field(
        default=None,
        description="Car/team identifier. When set, car performance factors are applied."
    )


class LapResult(BaseModel):
    """Simulated result for a single lap."""
    lap: int
    compound: TireCompound
    tire_age: int
    fuel_load_kg: float
    tire_deg_delta: float
    fuel_delta: float
    weather_delta: float
    track_temp_multiplier: float = 1.0
    driver_error_delta: float = 0.0
    car_performance_delta: float = 0.0
    predicted_lap_time: float
    cumulative_time: float
    is_pit_lap: bool = False


class StrategyResult(BaseModel):
    """Full result of a strategy simulation."""
    total_time: float
    total_laps: int
    pit_stop_count: int
    laps: list[LapResult]
    summary: str


class StrategyComparisonRequest(BaseModel):
    """Compare multiple strategies head-to-head."""
    strategies: list[StrategyRequest] = Field(
        min_length=2, max_length=5,
        description="2-5 strategies to compare"
    )
    labels: list[str] = Field(
        description="Labels for each strategy (e.g. '1-stop soft-hard')"
    )


# --- Track & Car Models ---

class TrackInfo(BaseModel):
    """Static information about an F1 circuit for the simulator."""
    id: str = Field(description="Unique track identifier (e.g. 'jeddah')")
    name: str = Field(description="Official circuit name")
    country: str
    city: str = ""
    total_laps: int = Field(ge=1, le=100)
    base_lap_time: float = Field(
        ge=60.0, le=150.0,
        description="Representative base lap time in seconds"
    )
    track_temperature: float = Field(
        ge=10.0, le=65.0,
        description="Typical track surface temperature in °C"
    )
    pit_stop_time_loss: float = Field(
        default=22.0, ge=15.0, le=35.0,
        description="Pit lane time cost in seconds"
    )
    track_length_km: float = Field(
        ge=2.0, le=8.0,
        description="Circuit length in km"
    )
    num_turns: int = Field(ge=3, le=30)
    drs_zones: int = Field(ge=0, le=5, default=1)
    track_type: str = Field(
        default="permanent",
        description="permanent | street | hybrid"
    )


class CarPerformance(BaseModel):
    """Performance profile for an F1 car/team."""
    id: str = Field(description="Unique car identifier (e.g. 'red_bull')")
    team: str
    car_name: str = ""
    color: str = Field(default="#ffffff", description="Team hex color for UI")
    # Performance factors (1.0 = baseline, <1 = advantage, >1 = disadvantage)
    power_unit_factor: float = Field(
        default=1.0, ge=0.8, le=1.2,
        description="Engine power factor. Lower = faster straights."
    )
    aero_efficiency_factor: float = Field(
        default=1.0, ge=0.8, le=1.2,
        description="Aerodynamic efficiency. Lower = faster in corners."
    )
    tire_management_factor: float = Field(
        default=1.0, ge=0.75, le=1.3,
        description="Tire wear rate multiplier. Lower = gentler on tires."
    )
    pit_crew_delta: float = Field(
        default=0.0, ge=-1.5, le=2.0,
        description="Seconds added/saved vs average pit stop."
    )
    weight_delta_kg: float = Field(
        default=0.0, ge=-5.0, le=5.0,
        description="Kg above/below minimum weight. Lighter = faster."
    )
