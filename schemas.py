from datetime import date
from pydantic import BaseModel, Field, ConfigDict

class PatientCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    age: int = Field(ge=0, le=120)
    gender: str
    phone: str = Field(min_length=5, max_length=30)
    email: str = ""
    blood_group: str = ""

class PatientOut(PatientCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    patient_code: str

class DoctorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    doctor_code: str
    full_name: str
    specialization: str
    phone: str
    room: str
    availability: str

class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    visit_date: date
    visit_time: str
    reason: str = ""

class AppointmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    appointment_code: str
    patient_id: int
    doctor_id: int
    visit_date: date
    visit_time: str
    reason: str
    status: str
    patient: PatientOut
    doctor: DoctorOut

class BillCreate(BaseModel):
    patient_id: int
    description: str = Field(min_length=2, max_length=200)
    amount: float = Field(gt=0)
    payment_status: str = "Unpaid"

class BillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    bill_code: str
    patient_id: int
    description: str
    amount: float
    payment_status: str
