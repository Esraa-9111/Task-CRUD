from fastapi import FastAPI, HTTPException, APIRouter
from pydantic import BaseModel, EmailStr
import os
from dotenv import load_dotenv
from supabase import Client, create_client,AuthApiError,AuthWeakPasswordError

router= APIRouter(prefix="/auth", tags=["auth"])

load_dotenv()

url:str =os.getenv('SUPABASE_URL')
key:str =os.getenv('SUPABASE_KEY')

supabase:Client = create_client(url, key)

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
        supabase.auth.sign_in_with_password({"email": login.email, "password": login.password})
        return "success"
    except:
        raise HTTPException(status_code=401, detail="Invalid login credentials")

