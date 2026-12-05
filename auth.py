from fastapi import HTTPException, APIRouter, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
import os
from dotenv import load_dotenv
from supabase import Client, create_client,AuthApiError,AuthWeakPasswordError
import jwt
from jwt import PyJWTError
from typing import Annotated


auth_router= APIRouter(prefix="/auth", tags=["auth"])
public_router= APIRouter(prefix="/public")
protected_router= APIRouter(prefix="/protected", tags=["protected"])

load_dotenv()

url:str =os.getenv('SUPABASE_URL')
key:str =os.getenv('SUPABASE_KEY')

supabase:Client = create_client(url, key)

security= HTTPBearer()

class Signup(BaseModel):
    email:EmailStr|None=None
    password:str|None=None

class Token(BaseModel):
    accesse_token: HTTPAuthorizationCredentials
 
@auth_router.post("/signup", status_code=201)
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
   
@auth_router.post("/login", status_code=200)
async def login(login:Signup):
    if (login.email is None or not login.email.strip() or
        login.password is None or not login.password.strip()):
        raise HTTPException(status_code=400, detail="Missing email/password")
    try: 
        supabase.auth.sign_in_with_password({"email": login.email, "password": login.password})
        response=supabase.auth.get_session()
        return response.access_token
    except:
        raise HTTPException(status_code=401, detail="Invalid login credentials")

@public_router.get("/info", status_code=200)
async def public_info():
    return {"message": "Welcome stranger! this info is public."}

async def protected_profile(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]):
    token = credentials.credentials
    try:
        response=supabase.auth.get_user(token)
        if response:
            return {"id":response.user.id, "email": response.user.email, "account-created date":response.user.created_at}
        else:
            raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        print(f"Auth error: {e}")
        raise HTTPException(status_code=401, detail="Invalid or expired token")
        
@protected_router.get("/profile", status_code=200)
async def profile(guard:Annotated[protected_profile, Depends()]):
    return guard

@auth_router.post("/logout", status_code=204)
async def log_out(guard:Annotated[protected_profile, Depends()]):
    supabase.auth.sign_out()
    return "user is signed out!"
