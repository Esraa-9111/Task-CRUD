from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
import connect_with_db as db
import os
from dotenv import load_dotenv
from supabase import Client, create_client,AuthApiError,AuthWeakPasswordError
import authentications as auths

load_dotenv()

url:str =os.getenv('SUPABASE_URL')
key:str =os.getenv('SUPABASE_KEY')

supabase:Client = create_client(url, key)

@asynccontextmanager
async def lifespan(FastAPI):
    db.create_db_and_tables()
    db.count_rows()
    yield

class CreatTasks(BaseModel):
    title:str|None =None 
    done :bool|None =False

class UpdateTasks(BaseModel):
    id:int|None=None
    title:str|None =None 
    done :bool|None =False

class Signup(BaseModel):
    email:EmailStr|None=None
    password:str|None=None

app = FastAPI(lifespan=lifespan)

task_objects = [
    { "id" : 1 , "title" : "surat al-kahf" , "done" : False},
    { "id" : 2 , "title" : "clean room" , "done" : False },
    { "id" : 3 , "title" : "eat breakfast" , "done" : True}
]

@app.get("/")
async def root():
    return { "name" : "Task API" , "version" : 1.0 , "endpoints" : ["/tasks"] }

@app.get("/health")
async def health():
    return { "status" : "ok" }

@app.get("/tasks")
async def task():
    return db.list_tasks()

@app.get("/tasks/{id}")
async def tasks_id(id : int):
    for task in db.list_tasks():
        if task.id == id:
            return task
    raise HTTPException(status_code=404, detail = f"item {id} not found")

@app.post("/tasks", status_code=201)
async def add_task(task: CreatTasks):
    if task.title is None or not task.title.strip():
         raise HTTPException(status_code=400, detail = "Title cannot be empty" )
    else:
        new_id = max((object.id for object in db.list_tasks()), default=0) + 1
        new_task=db.Tasks(id=new_id,title=task.title,done=task.done)
        db.create_tasks(new_task)
    return new_task
              
@app.put("/tasks/{id}")
async def update_task(new_task:UpdateTasks):
    for task in db.list_tasks():
        if task.id == new_task.id:
           if new_task.title is None or not new_task.title.strip():
               raise HTTPException(status_code=400, detail= "Envalid/Empty Bady") 
           else:
                task.title = new_task.title
                if task.done is not None:
                   task.done = new_task.done

                return task
    raise HTTPException(status_code=404, detail= f"item {new_task.id} not found")      

@app.delete("/task/{id}", status_code=204)
async def delete_task(id: int):
    idlist=[]
    for task in db.list_tasks():
        if task.id == id:
            db.delete_tasks(id)
            idlist.append(id)
    if id not in idlist:        
        raise HTTPException(status_code=404, detail= f"task {id} is not found")

@app.delete("/task", status_code=204)
async def delete_all():
    db.delete_tasks()

@app.post("/auth/signup", status_code=201)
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
   
@app.post("/auth/login", status_code=200)
async def login(login:Signup):
    if (login.email is None or not login.email.strip() or
        login.password is None or not login.password.strip()):
        raise HTTPException(status_code=400, detail="Missing email/password")
    try: 
        supabase.auth.sign_in_with_password({"email": login.email, "password": login.password})
        return "success"
    except:
        raise HTTPException(status_code=401, detail="Invalid login credentials")

