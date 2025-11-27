from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict

from .config import settings
from .storage import FileStateStore, InMemoryStateStore, StateStore


@dataclass
class Container:
    capacity: int
    level: int

    def remove(self, amount: int, *, unit: str) -> None:
        if amount <= 0:
            raise ValueError(f"{unit.capitalize()} amount must be positive")
        if self.level < amount:
            raise ValueError(f"Not enough {unit} left")
        self.level -= amount

    def add(self, amount: int, *, unit: str) -> None:
        if amount <= 0:
            raise ValueError(f"{unit.capitalize()} amount must be positive")
        if self.level + amount > self.capacity:
            raise ValueError(f"The {unit} container cannot hold that much")
        self.level += amount


@dataclass
class MachineState:
    water: Container
    coffee: Container

    def to_dict(self) -> Dict[str, Dict[str, int]]:
        return {"water": asdict(self.water), "coffee": asdict(self.coffee)}

    @classmethod
    def from_dict(cls, data: Dict[str, Dict[str, int]]) -> "MachineState":
        defaults = {
            "water": {
                "capacity": settings.water_capacity_ml,
                "level": settings.water_capacity_ml,
            },
            "coffee": {
                "capacity": settings.coffee_capacity_g,
                "level": settings.coffee_capacity_g,
            },
        }

        water_data = {**defaults["water"], **(data.get("water") or {})}
        coffee_data = {**defaults["coffee"], **(data.get("coffee") or {})}

        return cls(
            water=Container(**water_data),
            coffee=Container(**coffee_data),
        )


@dataclass(frozen=True)
class Recipe:
    water_ml: int
    coffee_g: int


RECIPES = {
    "espresso": Recipe(water_ml=24, coffee_g=8),
    "double_espresso": Recipe(water_ml=48, coffee_g=16),
    "americano": Recipe(water_ml=148, coffee_g=16),
    "ristretto": Recipe(water_ml=16, coffee_g=8),
}


class CoffeeMachine:
    """Small helper that keeps the water/coffee bookkeeping in one place."""

    def __init__(self, store: StateStore):
        self._store = store
        self._state = self._load_state()

    def _load_state(self) -> MachineState:
        raw = self._store.load()
        if not raw:
            return MachineState(
                water=Container(settings.water_capacity_ml, settings.water_capacity_ml),
                coffee=Container(settings.coffee_capacity_g, settings.coffee_capacity_g),
            )
        return MachineState.from_dict(raw)

    def _persist(self) -> None:
        self._store.save(self._state.to_dict())

    def brew(self, recipe_name: str) -> Dict[str, int]:
        recipe = RECIPES.get(recipe_name)
        if not recipe:
            raise ValueError("Unknown recipe")
        self._state.water.remove(recipe.water_ml, unit="water")
        self._state.coffee.remove(recipe.coffee_g, unit="coffee")
        self._persist()
        return {"water_ml": recipe.water_ml, "coffee_g": recipe.coffee_g}

    def fill_water(self, amount_ml: int) -> None:
        self._state.water.add(amount_ml, unit="water")
        self._persist()

    def fill_coffee(self, amount_g: int) -> None:
        self._state.coffee.add(amount_g, unit="coffee")
        self._persist()

    def status(self) -> Dict[str, Dict[str, int]]:
        return self._state.to_dict()


def build_machine() -> CoffeeMachine:
    backend = settings.state_backend.lower()
    store: StateStore

    if backend == "memory":
        store = InMemoryStateStore()
    else:
        store = FileStateStore(settings.state_file)

    return CoffeeMachine(store)


