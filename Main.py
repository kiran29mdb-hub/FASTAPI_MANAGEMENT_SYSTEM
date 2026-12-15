
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List

from Database import get_db
from Models import StudentDB

app = FastAPI(title="Student Management System with MySQL")


# =================================
# REQUEST MODELS
# =================================

# Single student model
class StudentCreate(BaseModel):
    name: str
    age: int
    course: str


# Multiple student model
class MultipleStudents(BaseModel):
    students: List[StudentCreate] = Field(min_length=1)


# Bulk update model
class StudentUpdate(BaseModel):
    id: int
    name: str
    age: int
    course: str


class MultipleStudentUpdates(BaseModel):
    students: List[StudentUpdate] = Field(min_length=1)


# Bulk delete model
class MultipleStudentDelete(BaseModel):
    student_ids: List[int] = Field(min_length=1)


# =================================
# GET: Retrieve all students
# =================================

@app.get("/students")
def get_students(db: Session = Depends(get_db)):

    students = db.query(StudentDB).all()

    return students


# =================================
# POST: Add a single student
# =================================

@app.post("/students", status_code=201)
def add_student(
    student: StudentCreate,
    db: Session = Depends(get_db)
):

    new_student = StudentDB(
        name=student.name,
        age=student.age,
        course=student.course
    )

    try:
        db.add(new_student)
        db.commit()
        db.refresh(new_student)

        return {
            "message": "Student added successfully",
            "student": new_student
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to add student"
        )


# =================================
# POST: Add multiple students
# =================================

@app.post("/students/bulk", status_code=201)
def add_multiple_students(
    data: MultipleStudents,
    db: Session = Depends(get_db)
):

    new_students = []

    try:
        for student in data.students:

            new_student = StudentDB(
                name=student.name,
                age=student.age,
                course=student.course
            )

            new_students.append(new_student)

        db.add_all(new_students)
        db.commit()

        return {
            "message": "Students added successfully",
            "total_added": len(new_students)
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to add students"
        )


# =================================
# GET: Retrieve multiple students
# =================================

@app.get("/students/bulk")
def get_multiple_students(
    ids: List[int] = Query(...),
    db: Session = Depends(get_db)
):

    if not ids:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one student ID"
        )

    students = db.query(StudentDB).filter(
        StudentDB.id.in_(ids)
    ).all()

    found_ids = {student.id for student in students}
    missing_ids = set(ids) - found_ids

    if missing_ids:
        raise HTTPException(
            status_code=404,
            detail=f"Student IDs not found: {sorted(missing_ids)}"
        )

    return {
        "message": "Students retrieved successfully",
        "total_found": len(students),
        "students": students
    }


# =================================
# PUT: Update multiple students
# =================================

@app.put("/students/bulk")
def update_multiple_students(
    data: MultipleStudentUpdates,
    db: Session = Depends(get_db)
):

    try:
        student_ids = [item.id for item in data.students]

        if len(student_ids) != len(set(student_ids)):
            raise HTTPException(
                status_code=400,
                detail="Duplicate student IDs are not allowed"
            )

        students = db.query(StudentDB).filter(
            StudentDB.id.in_(student_ids)
        ).all()

        student_map = {student.id: student for student in students}

        missing_ids = set(student_ids) - set(student_map.keys())

        if missing_ids:
            raise HTTPException(
                status_code=404,
                detail=f"Student IDs not found: {sorted(missing_ids)}"
            )

        for student_data in data.students:

            student = student_map[student_data.id]

            student.name = student_data.name
            student.age = student_data.age
            student.course = student_data.course

        db.commit()

        return {
            "message": "Students updated successfully",
            "total_updated": len(data.students)
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update students"
        )


# =================================
# DELETE: Delete multiple students
# =================================

@app.delete("/students/bulk")
def delete_multiple_students(
    data: MultipleStudentDelete,
    db: Session = Depends(get_db)
):

    try:
        student_ids = data.student_ids

        students = db.query(StudentDB).filter(
            StudentDB.id.in_(student_ids)
        ).all()

        found_ids = {student.id for student in students}
        missing_ids = set(student_ids) - found_ids

        if missing_ids:
            raise HTTPException(
                status_code=404,
                detail=f"Student IDs not found: {sorted(missing_ids)}"
            )

        for student in students:
            db.delete(student)

        db.commit()

        return {
            "message": "Students deleted successfully",
            "total_deleted": len(students)
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to delete students"
        )


# =================================
# GET: Retrieve one student
# =================================

@app.get("/students/{student_id}")
def get_student(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = db.query(StudentDB).filter(
        StudentDB.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


# =================================
# PUT: Update a single student
# =================================

@app.put("/students/{student_id}")
def update_student(
    student_id: int,
    student_data: StudentCreate,
    db: Session = Depends(get_db)
):

    student = db.query(StudentDB).filter(
        StudentDB.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student.name = student_data.name
    student.age = student_data.age
    student.course = student_data.course

    try:
        db.commit()
        db.refresh(student)

        return {
            "message": "Student updated successfully",
            "student": student
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update student"
        )


# =================================
# DELETE: Delete a single student
# =================================

@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = db.query(StudentDB).filter(
        StudentDB.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    try:
        db.delete(student)
        db.commit()

        return {
            "message": "Student deleted successfully"
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to delete student"
        )
