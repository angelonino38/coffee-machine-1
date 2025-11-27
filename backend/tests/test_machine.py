import pytest

from app.config import settings
from app.machine import CoffeeMachine, InMemoryStateStore


@pytest.fixture()
def machine():
    store = InMemoryStateStore()
    m = CoffeeMachine(store)
    baseline = m.status()
    water_deficit = settings.water_capacity_ml - baseline["water"]["level"]
    coffee_deficit = settings.coffee_capacity_g - baseline["coffee"]["level"]
    if water_deficit:
        m.fill_water(water_deficit)
    if coffee_deficit:
        m.fill_coffee(coffee_deficit)
    return m


def test_brew_espresso_reduces_resources(machine):
    before = machine.status()
    machine.brew("espresso")
    after = machine.status()
    assert after["water"]["level"] == before["water"]["level"] - 24
    assert after["coffee"]["level"] == before["coffee"]["level"] - 8


def test_brew_fails_when_empty(machine):
    machine.brew("espresso")
    machine.brew("double_espresso")
    machine.brew("americano")
    # drain water entirely
    machine._state.water.level = 0  # pylint: disable=protected-access
    with pytest.raises(ValueError):
        machine.brew("espresso")


def test_fill_overflow_guard(machine):
    with pytest.raises(ValueError):
        machine.fill_water(settings.water_capacity_ml)

