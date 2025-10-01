from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional
import json
import os
from pathlib import Path
from threading import Lock

app = FastAPI()

DATA_FILE = Path("students.json")
LOCK = Lock()

class Student(BaseModel):
    id: Optional[int] = None
    first_name: str = Field()
    last_name: str = Field()
    age: Optional[int] = Field(None, ge=0, example=20)
    major: Optional[str] = Field(None, example="Economics")

def read_data() -> List[dict]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
        except json.JSONDecodeError:
            return []

def write_data(items: List[dict]) -> None:
    with LOCK:
        with DATA_FILE.open("w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=4)

def get_next_id(items: List[dict]) -> int:
    if not items:
        return 1
    max_id = max((item.get("id", 0) for item in items))
    return max_id + 1


@app.get("/students/", response_model=List[Student])
def list_students():
    return read_data()

@app.get("/students/{student_id}", response_model=Student)
def get_student(student_id: int):
    items = read_data()
    for it in items:
        if it.get("id") == student_id:
            return it
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student topilmadi")

@app.post("/students/", response_model=Student, status_code=status.HTTP_201_CREATED)
def create_student(student: Student):
    items = read_data()
    new_id = get_next_id(items)
    student_dict = student.dict()
    student_dict["id"] = new_id
    items.append(student_dict)
    write_data(items)
    return student_dict

@app.put("/students/{student_id}", response_model=Student)
def update_student(student_id: int, student: Student):
    items = read_data()
    for idx, it in enumerate(items):
        if it.get("id") == student_id:
            updated = it.copy()
            body = student.dict(exclude_unset=True)
            body.pop("id", None)
            updated.update(body)
            items[idx] = updated
            write_data(items)
            return updated
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student topilmadi")

@app.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int):
    items = read_data()
    new_items = [it for it in items if it.get("id") != student_id]
    if len(new_items) == len(items):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student topilmadi")
    write_data(new_items)
    return None
