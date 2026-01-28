from fastapi import FastAPI, HTTPException 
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

#-----------------------------------------------------------------
# CREATE Operation Implementation
#-----------------------------------------------------------------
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

#-----------------------------------------------------------------
# READ Operations Implementation
#-----------------------------------------------------------------
@app.get("/todos", response_model=list[Todo])
def get_all_todos(
    completed: Optional[bool] = None,
    skip: int = 0,
    limit: int = 10
):
    """
    Get all todos with optional filtering
    
    - **completed**: Filter by completion status (optional)
    - **skip**: Number of items to skip (pagination)
    - **limit**: Maximum number of items to return
    """
    # Get all todos as a list
    all_todos = list(todos.values())

    # Filter by completed status if provided
    if completed is not None:
        all_todos = [todo for todo in all_todos if todo.completed == completed]

    # Apply pagination
    return all_todos[skip:skip + limit]

@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    """
    Get a specific todo by ID
    
    - **todo_id**: The ID of the todo to retrieve
    """
    if todo_id not in todos:
        raise HTTPException(
            status_code=404,
            detail=f"Todo with id {todo_id} not found"
        )
    return todos[todo_id]

#-----------------------------------------------------------------
# UPDATE Operation Implementation
#-----------------------------------------------------------------

@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, todo_update: TodoUpdate):
    """
    Update an existing todo
    
    - **todo_id**: The ID of the todo to update
    - **title**: New title (optional)
    - **description**: New description (optional)
    - **completed**: New completion status (optional)
    """
    if todo_id not in todos:
        raise HTTPException(
            status_code=404,
            detail=f"Todo with id {todo_id} not found"
        )

    existing_todo = todos[todo_id]
    
    # Get only the fields that were actually provided (not None)
    update_data = todo_update.model_dump(exclude_unset=True)

    # Create updated todo by copying existing and applying updates
    updated_todo = existing_todo.model_copy(update=update_data)

    # Store the updated todo
    todos[todo_id] = updated_todo 

    return updated_todo

#-----------------------------------------------------------------
# DELETE Operation Implementation
#-----------------------------------------------------------------

@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    """
    Delete a todo
    
    - **todo_id**: The ID of the todo to delete
    """
    if todo_id not in todos:
        raise HTTPException(
            status_code=404,
            detail=f"Todo with id {todo_id} not found"
        )    
    
    del todos[todo_id]

    # 204 No Content - successful deletion with no response body
    return None