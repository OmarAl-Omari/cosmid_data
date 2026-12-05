from pydantic import BaseModel, Field, ValidationError
from datetime import datetime


class SpaceStation(BaseModel):
    """Basic validation model for a space station also having"""

    model_config = {"validate_assignment": True}
    # model_config = ConfigDict(validate_assignment=True) same result

    station_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=1, max_length=50)
    crew_size: int = Field(ge=1, le=20)
    power_level: float = Field(ge=0.0, le=100.0)
    oxygen_level: float = Field(ge=0.0, le=100.0)

    last_maintenance: datetime = Field(defualt_factory=datetime.now)
    is_operational: bool = True
    notes: str | None = Field(default=None, max_length=200)


def create_defualt_station() -> SpaceStation:
    return (
        SpaceStation(
            station_id="42.0",
            name="hyperbolic",
            crew_size=19,
            power_level=99.99,
            oxygen_level=87,
            last_maintenance=datetime(2025, 3, 23, 12, 30)
        )
    )


def main() -> None:
    station: SpaceStation = create_defualt_station()
    print("Space Station Data Validation")
    print("========================================")
    print("Valid station created:")
    print(f"ID: {station.station_id}")
    print(f"Name: {station.name}")
    print(f"Crew: {station.crew_size} people")
    print(f"Power: {station.power_level}%")
    print(f"Oxygen: {station.oxygen_level}%")
    status = "Operational" if station.is_operational else "Stopped"
    print(f"Status: {status}")
    print(f"Last maintenance: {station.last_maintenance}")
    try:
        station.crew_size = 99
    except ValidationError as error:
        print("========================================")
        print("Expected validation error:")
        print(error.errors()[0]["msg"])


if __name__ == "__main__":
    main()
