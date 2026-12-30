from fastapi import FastAPI

from app.controllers import (
    category_controller,
    customer_controller,
    order_controller,
    product_controller,
)

app = FastAPI(
    title="Online Store Management API",
    description=(
        "REST API built with FastAPI, PostgreSQL and Psycopg raw SQL. "
        "The code follows a controller/service/repository layered architecture."
    ),
    version="1.0.0",
)

app.include_router(product_controller.router)
app.include_router(category_controller.router)
app.include_router(customer_controller.router)
app.include_router(order_controller.router)


@app.get("/", tags=["Health"])
def root():
    return {"message": "Online Store Management API is running"}
