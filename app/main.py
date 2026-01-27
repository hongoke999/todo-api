from fastapi import FastAPI 
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(title="Todo API", version="1.0.0")

# Pydantic models for data validation 
class TodoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    completed: bool = False

class TodoCreate(TodoBase):
    """Schema for creating a new todo"""
    pass 

class TodoUpdate(BaseModel):
    """Schema for updating a todo - all fields optional"""
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    completed: Optional[bool] = None 

class Todo(TodoBase):
    """Schema for todo response - includes ID"""
    id:int

    class Config:
        # Allows Pydantic to work with ORM models 
        from_attributes = True

# In-memory storage
todos: dict[int, Todo] = {}
todo_id_counter = 1

#Root endpoint
@app.get("/")
def read_root():
    return {"message": "Welcome to Todo API"}