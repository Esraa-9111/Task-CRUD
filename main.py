from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, Query
from pydantic import BaseModel, EmailStr
import connect_with_db as db
import auth
from typing import Annotated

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

app = FastAPI(lifespan=lifespan)

app.include_router(auth.auth_router)
app.include_router(auth.public_router)
app.include_router(auth.protected_router, dependencies=[Depends(auth.protected_profile)])
app.include_router(db.router, dependencies=[Depends(auth.protected_profile)])

@app.get("/")
async def root():
    return { "name" : "Task API" , "version" : 1.0 , "endpoints" : ["/tasks"] }

@app.get("/health")
async def health():
    return { "status" : "ok" }

@db.router.get("/tasks")
async def task():
    return db.list_tasks()

@db.router.get("/tasks/{id}")
async def tasks_id(id : int):
    for task in db.list_tasks():
        if task.id == id:
            return task
    raise HTTPException(status_code=404, detail = f"item {id} not found")

@db.router.post("/tasks", status_code=201)
async def add_task(task: CreatTasks):
    if task.title is None or not task.title.strip():
         raise HTTPException(status_code=400, detail = "Title cannot be empty" )
    else:
        new_id = max((object.id for object in db.list_tasks()), default=0) + 1
        new_task=db.Tasks(id=new_id,title=task.title,done=task.done)
        db.create_tasks(new_task)
    return new_task
              
@db.router.put("/tasks/{id}")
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

@db.router.delete("/task/{id}", status_code=204)
async def delete_task(id: int):
    idlist=[]
    for task in db.list_tasks():
        if task.id == id:
            db.delete_tasks(id)
            idlist.append(id)
    if id not in idlist:        
        raise HTTPException(status_code=404, detail= f"task {id} is not found")

@db.router.delete("/task", status_code=204)
async def delete_all():
    db.delete_tasks()
