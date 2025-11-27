from functools import lru_cache

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .machine import CoffeeMachine, build_machine
from .schemas import (
    FillCoffeeRequest,
    FillWaterRequest,
    MessageResponse,
    StatusResponse,
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allow_cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def get_machine() -> CoffeeMachine:
    return build_machine()


def _handle_error(exc: Exception) -> None:
    raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/status", response_model=StatusResponse)
def read_status(machine: CoffeeMachine = Depends(get_machine)):
    try:
        return machine.status()
    except Exception as exc:  # pragma: no cover
        _handle_error(exc)


@app.post("/brew/espresso", response_model=MessageResponse)
def make_espresso(machine: CoffeeMachine = Depends(get_machine)):
    return _brew("espresso", machine)


@app.post("/brew/double-espresso", response_model=MessageResponse)
def make_double_espresso(machine: CoffeeMachine = Depends(get_machine)):
    return _brew("double_espresso", machine)


@app.post("/brew/americano", response_model=MessageResponse)
def make_americano(machine: CoffeeMachine = Depends(get_machine)):
    return _brew("americano", machine)


@app.post("/fill/water", response_model=MessageResponse)
def fill_water(payload: FillWaterRequest, machine: CoffeeMachine = Depends(get_machine)):
    try:
        machine.fill_water(payload.amount_ml)
        return {"message": "Water filled", "status": machine.status()}
    except Exception as exc:
        _handle_error(exc)


@app.post("/fill/coffee", response_model=MessageResponse)
def fill_coffee(payload: FillCoffeeRequest, machine: CoffeeMachine = Depends(get_machine)):
    try:
        machine.fill_coffee(payload.amount_g)
        return {"message": "Coffee filled", "status": machine.status()}
    except Exception as exc:
        _handle_error(exc)


def _brew(recipe: str, machine: CoffeeMachine) -> MessageResponse:
    try:
        machine.brew(recipe)
        human_name = recipe.replace("_", " ").title()
        return {"message": f"{human_name} ready", "status": machine.status()}
    except Exception as exc:
        _handle_error(exc)

