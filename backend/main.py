import os
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, Field


# Load configuration from the project's .env file.
env_file = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_file)


# Open a connection to PostgreSQL.
def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=5,
    )


# Create the expenses table when the application starts.
@asynccontextmanager
async def lifespan(app: FastAPI):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    title VARCHAR(100) NOT NULL,
                    amount NUMERIC(10, 2) NOT NULL CHECK (amount > 0),
                    category VARCHAR(50) NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL
                        DEFAULT CURRENT_TIMESTAMP
                )
            """)

    yield


app = FastAPI(
    title="Expense Tracker API",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)

# Validate the data submitted when creating an expense.
class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    category: str = Field(min_length=1, max_length=50)


@app.get("/")
def home():
    return {"message": "Expense Tracker API is running"}


@app.get("/health")
def health():
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )

    return {"status": "ok", "database": "connected"}


@app.post("/expenses", status_code=201)
def add_expense(expense: ExpenseCreate):
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                INSERT INTO expenses (title, amount, category)
                VALUES (%s, %s, %s)
                RETURNING id, title, amount, category, created_at
                """,
                (expense.title, expense.amount, expense.category),
            )
            saved_expense = cursor.fetchone()

    return saved_expense


@app.get("/expenses")
def list_expenses():
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT id, title, amount, category, created_at
                FROM expenses
                ORDER BY id DESC
            """)
            expenses = cursor.fetchall()

    return expenses


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM expenses WHERE id = %s RETURNING id",
                (expense_id,),
            )
            deleted = cursor.fetchone()

            if deleted is None:
                raise HTTPException(
                    status_code=404,
                    detail="Expense not found",
                )

    return {"message": "Expense deleted", "id": expense_id}