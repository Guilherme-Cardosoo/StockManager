import os
import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import StockMovement
from app.schemas import (
    MovementCreate,
    MovementResponse,
    StockResponse
)

router = APIRouter(prefix="/stock", tags=["Stock"])

PRODUCT_SERVICE_URL = os.getenv(
    "PRODUCT_SERVICE_URL",
    "http://127.0.0.1:8001"
)


def validate_product(product_id: int):
    try:
        response = httpx.get(
            f"{PRODUCT_SERVICE_URL}/products/{product_id}",
            timeout=5.0
        )

        if response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        response.raise_for_status()

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="Product Service returned an error"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Product Service is unavailable"
        )


def calculate_balance(product_id: int, db: Session):
    movements = db.query(StockMovement).filter(
        StockMovement.product_id == product_id
    ).all()

    balance = 0

    for movement in movements:
        if movement.movement_type == "ENTRY":
            balance += movement.quantity
        else:
            balance -= movement.quantity

    return balance


@router.post("/entries", response_model=MovementResponse, status_code=201)
def register_entry(
    movement: MovementCreate,
    db: Session = Depends(get_db)
):
    validate_product(movement.product_id)

    new_movement = StockMovement(
        product_id=movement.product_id,
        movement_type="ENTRY",
        quantity=movement.quantity
    )

    db.add(new_movement)
    db.commit()
    db.refresh(new_movement)

    return new_movement


@router.post("/exits", response_model=MovementResponse, status_code=201)
def register_exit(
    movement: MovementCreate,
    db: Session = Depends(get_db)
):
    validate_product(movement.product_id)

    balance = calculate_balance(movement.product_id, db)

    if movement.quantity > balance:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock"
        )

    new_movement = StockMovement(
        product_id=movement.product_id,
        movement_type="EXIT",
        quantity=movement.quantity
    )

    db.add(new_movement)
    db.commit()
    db.refresh(new_movement)

    return new_movement


@router.get("/{product_id}", response_model=StockResponse)
def get_stock(product_id: int, db: Session = Depends(get_db)):
    validate_product(product_id)

    balance = calculate_balance(product_id, db)

    return StockResponse(
        product_id=product_id,
        quantity=balance
    )


@router.get("/{product_id}/history", response_model=list[MovementResponse])
def get_history(product_id: int, db: Session = Depends(get_db)):
    validate_product(product_id)

    return (
        db.query(StockMovement)
        .filter(StockMovement.product_id == product_id)
        .order_by(StockMovement.created_at.desc())
        .all()
    )