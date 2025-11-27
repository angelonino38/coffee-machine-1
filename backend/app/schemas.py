from pydantic import BaseModel, Field


class ContainerSnapshot(BaseModel):
    capacity: int
    level: int


class MessageResponse(BaseModel):
    message: str
    status: "StatusResponse"


class FillWaterRequest(BaseModel):
    amount_ml: int = Field(..., gt=0, description="Water added in milliliters")


class FillCoffeeRequest(BaseModel):
    amount_g: int = Field(..., gt=0, description="Coffee added in grams")


class StatusResponse(BaseModel):
    water: ContainerSnapshot
    coffee: ContainerSnapshot


MessageResponse.update_forward_refs()


