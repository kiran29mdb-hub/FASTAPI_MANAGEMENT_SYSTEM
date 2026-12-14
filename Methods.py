from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Management System")


# =================================
# DATA MODELS
# =================================

class Student(BaseModel):
    name: str
    age: int
    department: str


class Employee(BaseModel):
    name: str
    age: int
    department: str


# =================================
# TEMPORARY STORAGE
# =================================

student_records = []
employee_records = []


# =================================
# STUDENT APIs
# =================================

# POST: Add multiple students
@app.post("/students")
def add_students(students: list[Student]):

    added_students = []

    for student in students:
        new_student = student.model_dump()

        new_student["id"] = max(
            [s["id"] for s in student_records],
            default=0
        ) + 1

        student_records.append(new_student)
        added_students.append(new_student)

    return {
        "message": "Students added successfully",
        "total_added": len(added_students),
        "students": added_students
    }


# GET: Retrieve all students
@app.get("/students")
def get_students():

    return {"students": student_records}


# GET: Retrieve one student
@app.get("/students/{student_id}")
def get_student(student_id: int):

    for student in student_records:
        if student["id"] == student_id:
            return student

    raise HTTPException(status_code=404, detail="Student not found")


# PUT: Update student
@app.put("/students/{student_id}")
def update_student(student_id: int, updated_student: Student):

    for student in student_records:
        if student["id"] == student_id:

            student["name"] = updated_student.name
            student["age"] = updated_student.age
            student["department"] = updated_student.department

            return {
                "message": "Student updated successfully",
                "student": student
            }

    raise HTTPException(status_code=404, detail="Student not found")


# DELETE: Delete student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    for student in student_records:
        if student["id"] == student_id:

            student_records.remove(student)

            return {"message": "Student deleted successfully"}

    raise HTTPException(status_code=404, detail="Student not found")


# =================================
# EMPLOYEE APIs
# =================================

# POST: Add multiple employees
@app.post("/employees")
def add_employees(employees: list[Employee]):

    added_employees = []

    for employee in employees:
        new_employee = employee.model_dump()

        new_employee["id"] = max(
            [e["id"] for e in employee_records],
            default=0
        ) + 1

        employee_records.append(new_employee)
        added_employees.append(new_employee)

    return {
        "message": "Employees added successfully",
        "total_added": len(added_employees),
        "employees": added_employees
    }


# GET: Retrieve all employees
@app.get("/employees")
def get_employees():

    return {"employees": employee_records}


# GET: Retrieve one employee
@app.get("/employees/{employee_id}")
def get_employee(employee_id: int):

    for employee in employee_records:
        if employee["id"] == employee_id:
            return employee

    raise HTTPException(status_code=404, detail="Employee not found")


# PUT: Update employee
@app.put("/employees/{employee_id}")
def update_employee(employee_id: int, updated_employee: Employee):

    for employee in employee_records:
        if employee["id"] == employee_id:

            employee["name"] = updated_employee.name
            employee["age"] = updated_employee.age
            employee["department"] = updated_employee.department

            return {
                "message": "Employee updated successfully",
                "employee": employee
            }

    raise HTTPException(status_code=404, detail="Employee not found")


# DELETE: Delete employee
@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: int):

    for employee in employee_records:
        if employee["id"] == employee_id:

            employee_records.remove(employee)

            return {"message": "Employee deleted successfully"}

    raise HTTPException(status_code=404, detail="Employee not found")
