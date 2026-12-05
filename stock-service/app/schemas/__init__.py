from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class MovementCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class MovementResponse(BaseModel):
    id: int
    product_id: int
    movement_type: Literal["ENTRY", "EXIT"]
    quantity: int
    created_at: datetime

    model_config = {"from_attributes": True}


class StockResponse(BaseModel):
    product_id: int
    quantity: int