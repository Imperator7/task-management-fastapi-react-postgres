import bcrypt
from psycopg2.errors import UniqueViolation
import datetime
import jwt
import os
from fastapi import HTTPException

SECRET_KEY = os.getenv("SECRET_KEY")

def hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt()).decode()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())

def create_user(conn, email:str, password:str, name: str):
    hashed_password = hash_password(password)
    
    try: 
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO accounts (email, hashed_password, name) VALUES (%s,%s,%s) RETURNING id, email", (email, hashed_password, name)
            )
            user = cur.fetchone()
            conn.commit()
            return user
    except UniqueViolation:
        conn.rollback()   
        raise ValueError("Email already registered")

def create_token(email: str) -> str:
    return jwt.encode({
        "email": email,
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=15)
    }, SECRET_KEY, algorithm="HS256")

def get_user_by_email(conn, email: str) -> any:
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM accounts WHERE email = %s", (email,))
            user = cur.fetchone()
    except ValueError as e:
        raise HTTPException(400, detail=str(e))
    
    return user
