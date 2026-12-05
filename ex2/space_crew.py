from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, ValidationError, model_validator


class CrewRanks(Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    """One crew member."""

    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: CrewRanks = Field(...)
    age: int = Field(ge=18, le=80)
    specialization: str = Field(min_length=3, max_length=30)
    years_experience: int = Field(ge=0, le=50)
    is_active: bool = True


class SpaceMission(BaseModel):
    """A mission containing a validated list of CrewMember models."""

    model_config = {"validate_assignment": True}

    mission_id: str = Field(min_length=5, max_length=15)
    mission_name: str = Field(min_length=3, max_length=100)
    destination: str = Field(min_length=3, max_length=50)
    launch_date: datetime = Field(default_factory=datetime.now)
    duration_days: int = Field(ge=1, le=3650)
    crew: list[CrewMember] = Field(min_length=1, max_length=12)
    mission_status: str = "planned"
    budget_millions: float = Field(ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def check_id(self) -> "SpaceMission":
        if not self.mission_id.startswith("M"):
            raise ValueError('Mission ID must start with "M"')
        return self

    @model_validator(mode="after")
    def check_leader(self) -> "SpaceMission":
        leaders = [
            member for member in self.crew
            if member.rank in (CrewRanks.COMMANDER, CrewRanks.CAPTAIN)
        ]
        if not leaders:
            raise ValueError(
                "Mission must have at least one Commander or Captain")
        return self

    @model_validator(mode="after")
    def check_experience(self) -> "SpaceMission":
        if self.duration_days > 365:
            experienced = [
                member for member in self.crew
                if member.years_experience >= 5
            ]
            # experienced / total >= 0.5, written without division
            if len(experienced) * 2 < len(self.crew):
                raise ValueError(
                    "Long missions (> 365 days) need at least 50% "
                    "experienced crew (5+ years)")
        return self

    @model_validator(mode="after")
    def check_active(self) -> "SpaceMission":
        if not all(member.is_active for member in self.crew):
            raise ValueError("All crew members must be active")
        return self


def create_member(
    member_id: str,
    name: str,
    rank: CrewRanks,
    age: int,
    specialization: str,
    years_experience: int,
) -> CrewMember:
    return CrewMember(
        member_id=member_id,
        name=name,
        rank=rank,
        age=age,
        specialization=specialization,
        years_experience=years_experience,
    )


def create_mission() -> SpaceMission:
    """Create a valid mission with initial values."""
    return SpaceMission(
        mission_id="M2024_MARS",
        mission_name="Mars Colony Establishment",
        destination="Mars",
        launch_date=datetime(2026, 6, 1, 8, 0),
        duration_days=900,
        budget_millions=2500.0,
        crew=[
            create_member("CM001", "Sarah Connor", CrewRanks.COMMANDER,
                          45, "Mission Command", 15),
            create_member("CM002", "John Smith", CrewRanks.LIEUTENANT,
                          38, "Navigation", 8),
            create_member("CM003", "Alice Johnson", CrewRanks.OFFICER,
                          29, "Engineering", 3),
        ],
    )


def main() -> None:
    print("Space Mission Crew Validation")
    print("=" * 41)

    mission = create_mission()
    print("Valid mission created:")
    print(f"Mission: {mission.mission_name}")
    print(f"ID: {mission.mission_id}")
    print(f"Destination: {mission.destination}")
    print(f"Duration: {mission.duration_days} days")
    print(f"Budget: ${mission.budget_millions}M")
    print(f"Crew size: {len(mission.crew)}")
    print("Crew members:")
    for member in mission.crew:
        print(f"- {member.name} ({member.rank.value}) "
              f"- {member.specialization}")
    print()
    print("=" * 41)

    print("Expected validation error:")
    try:
        # Replace the crew with one that has no Commander or Captain
        mission.crew = [
            create_member("CM010", "John Smith", CrewRanks.LIEUTENANT,
                          38, "Navigation", 8),
            create_member("CM011", "Alice Johnson", CrewRanks.OFFICER,
                          29, "Engineering", 3),
        ]
    except ValidationError as error:
        message = error.errors()[0]["msg"]
        print(message.removeprefix("Value error, "))


if __name__ == "__main__":
    main()
