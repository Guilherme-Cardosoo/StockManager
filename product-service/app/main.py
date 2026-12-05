from fastapi import FastAPI
from app.database import Base, engine
from app import models
from app.routes import router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="StockManager - Product Service",
    description="Microsserviço responsável pelo gerenciamento de produtos.",
    version="1.0.0"
)

app.include_router(router)

@app.get("/")
def root():
    return {"message": "Product Service is running!"}