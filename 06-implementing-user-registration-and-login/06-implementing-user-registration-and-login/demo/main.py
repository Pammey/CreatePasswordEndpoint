# Reference / checkpoint file — NOT a starter file to copy-paste from.
#
# This is what main.py should look like at the END of this topic's demo.
#
# Run with: uvicorn main:app --reload

from multiprocessing import connection

from fastapi import FastAPI, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from database import SessionLocal
from models import Product, User
from pydantic import BaseModel
import bcrypt
import mysql.connector
from schemas import (
    ProductCreate, ProductOut, ProductUpdate,
    UserOut, UserCreate, LoginRequest, TokenResponse,
)
from auth import hash_password, verify_password

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="your_mysql_password",
        database="your_database"
    )


@app.get("/products", response_model=List[ProductOut])
def get_all_products(
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    if category:
        query = query.filter(Product.category == category)
    return query.offset(skip).limit(limit).all()


@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/products", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    existing_product = db.query(Product).filter(Product.name == product.name).first()
    if existing_product:
        raise HTTPException(status_code=400, detail="A product with this name already exists")

    new_product = Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@app.put("/products/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    for field, value in product_data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = hash_password(user_data.password)

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hashed
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "access_token": f"user_id_{user.id}",
        "token_type": "bearer"
    }


class PasswordChange(BaseModel):
    current_password: str
    new_password: str


@app.put("/users/{user_id}/password", response_model=UserOut)
def change_password(user_id: int, old_password: str, new_password: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(user_id == User.id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    if not verify_password(old_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect")

    hashed_new = hash_password(new_password)

    setattr(user, "password_hash", hashed_new)
    db.commit()
    db.refresh(user)
    return user
    # connection = None
    # cursor = None

    # try:
    #     # Connect to MySQL
    #     connection = get_db_connection()
    #     cursor = connection.cursor(dictionary=True)

    #     # Find the user
    #     cursor.execute(
    #         "SELECT password_hash FROM users WHERE id = %s",
    #         (user_id,)
    #     )

    #     user = cursor.fetchone()

    #     # Check if user exists
    #     if user is None:
    #         raise HTTPException(
    #             status_code=404,
    #             detail="User not found"
    #         )

    #     # Verify current password
    #     if not bcrypt.checkpw(
    #         data.current_password.encode("utf-8"),
    #         user["password_hash"].encode("utf-8")
    #     ):
    #         raise HTTPException(
    #             status_code=400,
    #             detail="Current password is incorrect"
    #         )

    #     # Hash new password
    #     new_password_hash = bcrypt.hashpw(
    #         data.new_password.encode("utf-8"),
    #         bcrypt.gensalt()
    #     )

    #     # Update password in MySQL
    #     cursor.execute(
    #         "UPDATE users SET password_hash = %s WHERE id = %s",
    #         (new_password_hash.decode("utf-8"), user_id)
    #     )

    #     connection.commit()

    #     return {
    #         "message": "Password changed successfully"
    #     }

    # except HTTPException:
    #     raise

    # except Exception:
    #     if connection is not None:
    #         connection.rollback()

    #     raise HTTPException(
    #         status_code=500,
    #         detail="An error occurred while changing the password"
    #     )

    # finally:
    #     if cursor is not None:
    #         cursor.close()

    #     if connection is not None:
    #         connection.close()
