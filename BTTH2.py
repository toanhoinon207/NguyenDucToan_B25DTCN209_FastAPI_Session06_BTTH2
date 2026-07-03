from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class Student(BaseModel):
    code: str
    name: str = Field(min_length = 1)
    email: str = Field(min_length = 1)
    age: int = Field(gt = 0)

@app.post("/students", status_code = status.HTTP_201_CREATED)
def add_student(student: Student):
    for s in students:
        if s["code"] == student.code:
            raise HTTPException(
                status_code = status.HTTP_409_CONFLICT,
                detail = "Student code already exists"
            )
    new_student = {
        "id": len(students) + 1,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }
    students.append(new_student)
    return new_student

@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None),
    max_age: Optional[int] = Query(None)
):
    result = []
    for student in students:
        if keyword is not None:
            if keyword.lower() not in student["name"].lower() and keyword.lower() not in student["code"].lower() and keyword.lower() not in student["email"].lower():
                continue
        if min_age is not None:
            if student["age"] < min_age:
                continue
        if max_age is not None:
            if student["age"] > max_age:
                continue
        result.append(student)
    return result

@app.get("/students/{student_id}")
def get_student_detail(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student
    raise HTTPException(
        status_code = status.HTTP_404_NOT_FOUND,
        detail = "Student not found"
    )

@app.put("/students/{student_id}")
def update_student(student_id: int, update_student: Student):
    student = None
    for s in students:
        if s["id"] == student_id:
            student = s
            break
    if student is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Student not found"
        )
    for s in students:
        if s["code"] == update_student.code and s["id"] != student_id:
            raise HTTPException(
                status_code = status.HTTP_409_CONFLICT,
                detail = "Student code already exists"
            )
    student.update(update_student.model_dump())
    return student

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            students.remove(student)
            return {
                "message": "Student deleted successfully"
            }
    raise HTTPException(
        status_code = status.HTTP_404_NOT_FOUND,
        detail = "Student not found"
    )