# Online Store Management System API

A backend REST API built for the **Online Store Management System** assignment using FastAPI, PostgreSQL, Psycopg 3, Pydantic and raw SQL. The project is separated into controller, service, repository, model, schema and database layers.

> **Database rule:** Every database operation is written as parameterized raw SQL through Psycopg. SQLAlchemy and other ORM frameworks are not used.

## Features

- Product CRUD, lookup by ID and filtering by category.
- Category CRUD.
- Customer registration and CRUD, with unique email addresses.
- Order creation with one or more products, server-calculated totals and stored unit-price snapshots.
- Stock validation and automatic stock reduction during order creation.
- Database transaction handling for order and stock changes.
- Stock restoration when an eligible order is cancelled.
- Order lookup, customer order history and order status updates.
- Pydantic request validation, meaningful HTTP errors and parameterized SQL.

## Project structure

```text
online_store_project/
├── app/
│   ├── main.py
│   ├── models/
│   │   ├── product.py
│   │   ├── category.py
│   │   ├── customer.py
│   │   └── order.py
│   ├── schemas/
│   │   ├── common.py
│   │   ├── product_schema.py
│   │   ├── category_schema.py
│   │   ├── customer_schema.py
│   │   └── order_schema.py
│   ├── repositories/
│   │   ├── product_repository.py
│   │   ├── category_repository.py
│   │   ├── customer_repository.py
│   │   └── order_repository.py
│   ├── services/
│   │   ├── product_service.py
│   │   ├── category_service.py
│   │   ├── customer_service.py
│   │   └── order_service.py
│   ├── controllers/
│   │   ├── product_controller.py
│   │   ├── category_controller.py
│   │   ├── customer_controller.py
│   │   └── order_controller.py
│   └── database/
│       └── connection.py
├── sql/
│   ├── schema.sql
│   └── seed.sql
├── postman/
│   └── Online_Store_API.postman_collection.json
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer
- PostgreSQL 13 or newer
- pip
- Postman (optional; Swagger UI is included through FastAPI)

## Setup and execution

### 1. Create the PostgreSQL database

Open `psql` or pgAdmin and create the database:

```sql
CREATE DATABASE online_store_db;
```

Connect to `online_store_db`, then execute `sql/schema.sql`.

Using `psql` from the project directory:

```bash
psql -U postgres -d online_store_db -f sql/schema.sql
```

Optional sample data can be inserted with:

```bash
psql -U postgres -d online_store_db -f sql/seed.sql
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the database connection

Copy `.env.example` to `.env` and update the PostgreSQL username, password, host, port and database name.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

Example:

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/online_store_db
```

Do not commit `.env` or real database credentials to GitHub. The `.gitignore` file excludes `.env`.

### 5. Start the FastAPI application

Run this command from the project root (`online_store_project`):

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Root/health response: `http://127.0.0.1:8000/`

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/products/` | Create product |
| GET | `/products/` | Get all products |
| GET | `/products/{product_id}` | Get product by ID |
| GET | `/products/category/{category_id}` | Filter products by category |
| PUT | `/products/{product_id}` | Update product |
| DELETE | `/products/{product_id}` | Delete product |
| POST | `/categories/` | Create category |
| GET | `/categories/` | Get all categories |
| GET | `/categories/{category_id}` | Get category by ID |
| PUT | `/categories/{category_id}` | Update category |
| DELETE | `/categories/{category_id}` | Delete category |
| POST | `/customers/` | Register customer |
| GET | `/customers/` | Get all customers |
| GET | `/customers/{customer_id}` | Get customer by ID |
| PUT | `/customers/{customer_id}` | Update customer |
| DELETE | `/customers/{customer_id}` | Delete customer |
| POST | `/orders/` | Create order |
| GET | `/orders/` | Get all orders |
| GET | `/orders/{order_id}` | Get order by ID |
| GET | `/orders/customer/{customer_id}` | Get a customer's orders |
| PATCH | `/orders/{order_id}/status` | Update order status |
| PATCH | `/orders/{order_id}/cancel` | Cancel order and restore stock |

## Example request bodies

Create a product:

```json
{
  "product_name": "Wireless Mouse",
  "description": "2.4 GHz wireless mouse",
  "price": 2500.00,
  "stock_quantity": 25,
  "category_id": 1
}
```

Register a customer:

```json
{
  "full_name": "Alex Perera",
  "email": "alex@example.com",
  "contact_number": "0771234567",
  "delivery_address": "No. 10, Main Road, Colombo"
}
```

Create an order containing multiple products:

```json
{
  "customer_id": 1,
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 2, "quantity": 1}
  ]
}
```

The client sends only product IDs and quantities. The backend reads current prices from the database and calculates each subtotal and the order total. Do not send a total amount in the request.

Update order status:

```json
{
  "status": "Confirmed"
}
```

Allowed status values are `Pending`, `Confirmed`, `Processing`, `Shipped`, `Delivered` and `Cancelled`.

## Order and stock rules implemented

1. A customer must already exist before an order can be created.
2. An order must include at least one item.
3. Product quantities must be positive and cannot exceed current available stock.
4. Prices and the order total are calculated by the backend from database product prices.
5. Product rows are read with `FOR UPDATE` while creating an order to prevent concurrent requests from overselling stock.
6. Creating the order, inserting its items and reducing stock all happen in one database transaction. Any failure rolls the transaction back.
7. Cancellation is allowed while the order is `Pending`, `Confirmed` or `Processing`. It restores the exact quantities in the order and then changes the status to `Cancelled`, within one transaction. Shipped, delivered and already-cancelled orders cannot be cancelled.
8. Status progression is `Pending → Confirmed → Processing → Shipped → Delivered`. Invalid transitions return HTTP 409.
9. A category cannot be deleted while products refer to it. A product cannot be deleted if an order item refers to it. A customer cannot be deleted while orders refer to them.

The assignment asks for cancellation of an eligible order but does not define eligibility or a status-transition table; the policies above are the implementation choices used in this project.

## API testing

Import `postman/Online_Store_API.postman_collection.json` into Postman. Set the collection variables if needed. The collection includes sample requests for categories, products, customers and orders, including insufficient-stock and cancellation scenarios. Run the requests in this order for a clean first-time test:

1. Create category.
2. Create product(s) using the returned category ID.
3. Register customer.
4. Create an order using the returned product and customer IDs.
5. Retrieve customer orders and update order status.
6. Cancel an eligible order, then retrieve the products to verify stock restoration.
7. Try creating an order with a quantity greater than stock to check the error response.

You should capture your own Postman or Swagger screenshots after running the API against your local PostgreSQL database and include them with your final academic submission. The project ZIP does not contain fabricated test screenshots or a GitHub URL.

## Submission notes

- `sql/schema.sql` creates all five required tables and foreign-key relationships.
- `.env.example` lists the required environment variable without a real password.
- `requirements.txt` lists the Python dependencies.
- `postman/Online_Store_API.postman_collection.json` provides an importable API test collection.
- Create your own GitHub repository and add its URL to your submission after testing.
