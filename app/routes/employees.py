from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Employee
from app.schemas import EmployeeCreate, EmployeeUpdate, EmployeeResponse


router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)


# =========================================================
# CREATE ONE EMPLOYEE
# =========================================================

@router.post("/", response_model=EmployeeResponse)
def create_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db)
):
    existing_employee = db.query(Employee).filter(
        Employee.email == employee.email
    ).first()

    if existing_employee:
        raise HTTPException(
            status_code=400,
            detail="Employee with this email already exists"
        )

    new_employee = Employee(
        name=employee.name,
        email=employee.email,
        department=employee.department,
        designation=employee.designation,
        salary=employee.salary
    )

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return new_employee


# =========================================================
# CREATE MULTIPLE EMPLOYEES
# =========================================================

@router.post("/bulk", response_model=list[EmployeeResponse])
def create_multiple_employees(
    employees: list[EmployeeCreate],
    db: Session = Depends(get_db)
):
    new_employees = []

    for employee in employees:

        existing_employee = db.query(Employee).filter(
            Employee.email == employee.email
        ).first()

        if existing_employee:
            raise HTTPException(
                status_code=400,
                detail=f"Employee with email {employee.email} already exists"
            )

        new_employee = Employee(
            name=employee.name,
            email=employee.email,
            department=employee.department,
            designation=employee.designation,
            salary=employee.salary
        )

        new_employees.append(new_employee)

    db.add_all(new_employees)
    db.commit()

    for employee in new_employees:
        db.refresh(employee)

    return new_employees


# =========================================================
# GET ALL EMPLOYEES
# =========================================================

@router.get("/", response_model=list[EmployeeResponse])
def get_all_employees(
    db: Session = Depends(get_db)
):
    employees = db.query(Employee).all()

    return employees


# =========================================================
# GET ONE EMPLOYEE BY ID
# =========================================================

@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee


# =========================================================
# UPDATE EMPLOYEE
# =========================================================

@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    employee.name = employee_data.name
    employee.email = employee_data.email
    employee.department = employee_data.department
    employee.designation = employee_data.designation
    employee.salary = employee_data.salary

    db.commit()
    db.refresh(employee)

    return employee


# =========================================================
# DELETE EMPLOYEE
# =========================================================

@router.delete("/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    db.delete(employee)
    db.commit()

    return {
        "message": "Employee deleted successfully",
        "employee_id": employee_id
    }