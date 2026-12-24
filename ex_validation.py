from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field

app = FastAPI()


class ContactCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    message: str = Field(min_length=10, max_length=500)
    phone: str | None = None


contacts = []


@app.post("/contact", status_code=201)
def create_contact(contact: ContactCreate):
    contacts.append(contact.model_dump())
    return {
        "message": f"მადლობა, {contact.name}! პასუხს მოგწერთ: {contact.email}"
    }


@app.get("/contact/count")
def contact_count():
    return {"count": len(contacts)}


class EmployeeBase(BaseModel):
    full_name: str = Field(min_length=3)
    email: EmailStr
    hired_at: date


class EmployeeCreate(EmployeeBase):
    salary: float = Field(gt=0)
    hr_note: str | None = None


class EmployeeOut(EmployeeBase):
    id: int


employees = {}


@app.post("/employees", status_code=201, response_model=EmployeeOut)
def create_employee(employee: EmployeeCreate):
    employee_id = len(employees) + 1
    employees[employee_id] = {"id": employee_id, **employee.model_dump()}
    return employees[employee_id]


@app.get("/employees", response_model=list[EmployeeOut])
def list_employees():
    return list(employees.values())


@app.get("/employees/{employee_id}", response_model=EmployeeOut)
def get_employee(employee_id: int):
    if employee_id not in employees:
        raise HTTPException(status_code=404, detail="თანამშრომელი ვერ მოიძებნა")
    return employees[employee_id]
