"""F1 car/team performance data for the strategy simulator.

Each car has performance factors that affect lap time calculation:
- power_unit_factor: Engine power (lower = faster on straights)
- aero_efficiency_factor: Aero efficiency (lower = faster in corners)
- tire_management_factor: Tire wear rate (lower = gentler on tires)
- pit_crew_delta: Seconds added/saved vs average pit stop
- weight_delta_kg: Kg above/below minimum weight

All factors use 1.0 as baseline. Values are approximations inspired
by real-world 2024 season performance characteristics.
"""

from src.models.schemas import CarPerformance

CARS: dict[str, CarPerformance] = {
    "red_bull": CarPerformance(
        id="red_bull", team="Red Bull Racing", car_name="RB20",
        color="#3671C6",
        power_unit_factor=0.96, aero_efficiency_factor=0.94,
        tire_management_factor=0.92, pit_crew_delta=-0.5, weight_delta_kg=0.0,
    ),
    "mclaren": CarPerformance(
        id="mclaren", team="McLaren", car_name="MCL38",
        color="#FF8000",
        power_unit_factor=0.97, aero_efficiency_factor=0.95,
        tire_management_factor=0.96, pit_crew_delta=-0.3, weight_delta_kg=0.0,
    ),
    "ferrari": CarPerformance(
        id="ferrari", team="Ferrari", car_name="SF-24",
        color="#E8002D",
        power_unit_factor=0.95, aero_efficiency_factor=0.97,
        tire_management_factor=1.0, pit_crew_delta=0.0, weight_delta_kg=0.5,
    ),
    "mercedes": CarPerformance(
        id="mercedes", team="Mercedes", car_name="W15",
        color="#27F4D2",
        power_unit_factor=0.96, aero_efficiency_factor=0.98,
        tire_management_factor=0.97, pit_crew_delta=-0.2, weight_delta_kg=1.0,
    ),
    "aston_martin": CarPerformance(
        id="aston_martin", team="Aston Martin", car_name="AMR24",
        color="#229971",
        power_unit_factor=0.98, aero_efficiency_factor=1.0,
        tire_management_factor=1.02, pit_crew_delta=0.2, weight_delta_kg=1.5,
    ),
    "alpine": CarPerformance(
        id="alpine", team="Alpine", car_name="A524",
        color="#FF87BC",
        power_unit_factor=1.02, aero_efficiency_factor=1.03,
        tire_management_factor=1.05, pit_crew_delta=0.3, weight_delta_kg=2.0,
    ),
    "williams": CarPerformance(
        id="williams", team="Williams", car_name="FW46",
        color="#64C4FF",
        power_unit_factor=0.98, aero_efficiency_factor=1.05,
        tire_management_factor=1.04, pit_crew_delta=0.5, weight_delta_kg=2.5,
    ),
    "rb": CarPerformance(
        id="rb", team="RB", car_name="VCARB 01",
        color="#6692FF",
        power_unit_factor=1.0, aero_efficiency_factor=1.02,
        tire_management_factor=1.03, pit_crew_delta=0.3, weight_delta_kg=1.0,
    ),
    "kick_sauber": CarPerformance(
        id="kick_sauber", team="Kick Sauber", car_name="C44",
        color="#52E252",
        power_unit_factor=1.03, aero_efficiency_factor=1.05,
        tire_management_factor=1.06, pit_crew_delta=0.5, weight_delta_kg=3.0,
    ),
    "haas": CarPerformance(
        id="haas", team="Haas", car_name="VF-24",
        color="#B6BABD",
        power_unit_factor=1.01, aero_efficiency_factor=1.04,
        tire_management_factor=1.05, pit_crew_delta=0.4, weight_delta_kg=2.0,
    ),
}


def get_all_cars() -> list[CarPerformance]:
    """Return all available cars sorted by team name."""
    return sorted(CARS.values(), key=lambda c: c.team)


def get_car(car_id: str) -> CarPerformance | None:
    """Look up a car by its unique identifier."""
    return CARS.get(car_id)
