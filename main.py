from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from db.connection import get_db
import services.auth as auth_service

class AccountRegister(BaseModel):
    name: str
    email: str
    password: str

class AccountLogin(BaseModel):
    email: str
    password: str

app = FastAPI()

@app.get("/")
def root():
    return {"message": "hello world"}

@app.post("/auth/register")
def register(account: AccountRegister, conn=Depends(get_db)):
    try:
        user = auth_service.create_user(conn, account.email, account.password, account.name)
    except ValueError as e:
        raise HTTPException(400, detail=str(e))

    print(user)

    return {"message": f"Account for {account.name} has been registered successfully!", "token": f"{auth_service.create_token(user["email"])}"}

@app.post("/auth/login")
def login(account: AccountLogin, conn=Depends(get_db)):
    user = auth_service.get_user_by_email(conn, account.email)

    if user is None or not auth_service.verify_password(account.password, user["hashed_password"]):
        raise HTTPException(401, "Invalid credentials")
    
    token = auth_service.create_token(user["email"])

    return {"message": f"{user["name"]}, you are logged in successfully.", "token": token}
