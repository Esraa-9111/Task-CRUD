from fastapi import HTTPException, APIRouter, Depends, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
import os
from dotenv import load_dotenv
from supabase import Client, create_client,AuthApiError,AuthWeakPasswordError
import jwt
from jwt import PyJWTError
from typing import Annotated

router= APIRouter(prefix="/auth", tags=["auth"])

load_dotenv()

url:str =os.getenv('SUPABASE_URL')
key:str =os.getenv('SUPABASE_KEY')

supabase:Client = create_client(url, key)

oauth2 = OAuth2PasswordBearer(tokenUrl="http://localhost:8000")

secret_key = "0a1c28c9-87e8-4859-a6cc-336850d0f753"
algorithm = "HS256"

class Signup(BaseModel):
    email:EmailStr|None=None
    password:str|None=None

@router.post("/auth/signup", status_code=201)
async def signup(signup:Signup):
    if (
        signup.email is None or not signup.email.strip()
        or signup.password is None or not signup.password.strip()
        ):
            raise HTTPException(status_code=400, detail="Missing email/password")
    try:
        supabase.auth.sign_up({"email": signup.email, "password": signup.password})
        return "created"
    except AuthWeakPasswordError:
        raise HTTPException(status_code=400, detail="Password is too weak")
    except AuthApiError as e:
        if "User already registered" in str(e):
            raise HTTPException(status_code=409, detail="User already registered")
        raise HTTPException(status_code=400, detail=str(e))
   
@router.post("/auth/login", status_code=200)
async def login(login:Signup):
    if (login.email is None or not login.email.strip() or
        login.password is None or not login.password.strip()):
        raise HTTPException(status_code=400, detail="Missing email/password")
    try: 
        response=supabase.auth.sign_in_with_password({"email": login.email, "password": login.password})
        return response.session.access_token
    except:
        raise HTTPException(status_code=401, detail="Invalid login credentials")

@router.get("/public/info", status_code=200)
async def public_info():
    return {"message": "Welcome stranger! this info is public."}

@router.get("/protected/profile")
async def protected_profile(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(
                status_code=401,
                detail="Access token required"
            )
    token = auth_header.removeprefix("Bearer ").strip() 
    return token
    