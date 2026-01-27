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
    return {
        "message": "Welcome to the Todo List API",
        "docs": "/docs",
        "endpoints": {
            "create": "POST /todos",
            "list": "GET /todos",
            "get": "GET /todos/{id}",
            "update": "PUT /todos/{id}",
            "delete": "DELETE /todos/{id}",
            "search": "GET /todos/search/?q=query",
            "stats": "GET /todos/stats/summary"
        }
    }

# CREATE
@app.post("/todos", response_model=Todo, status_code=201)
def create_todo(todo: TodoCreate):
    """
    Create a new todo item
    
    - **title**: Title of the todo (required, 1-100 chars)
    - **description**: Optional description (max 500 chars)
    - **completed**: Completion status (default: false)
    """
    global todo_id_counter 

    # Create new Todo with auto-generated ID
    new_todo = Todo(
        id=todo_id_counter,
        title=todo.title,
        description=todo.description,
        complete=todo.completed
    )

    # Store in memory
    todos[todo_id_counter] = new_todo 

    # Increment counter for next todo
    todo_id_counter += 1

    return new_todo
