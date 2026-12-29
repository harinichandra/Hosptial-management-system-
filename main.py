from datetime import date
from uuid import uuid4
from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from .database import Base, engine, get_db
from . import models, schemas
from .realtime import manager

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediCare Hospital Management API", version="1.0.0",
              description="Demo hospital administration API — no AI features.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

@app.get("/")
def root():
    return {"name": "MediCare HMS API", "status": "running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/dashboard/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    today = date.today()
    return {
        "patients": db.query(models.Patient).count(),
        "doctors": db.query(models.Doctor).count(),
        "appointments_today": db.query(models.Appointment).filter(models.Appointment.visit_date == today).count(),
        "waiting": db.query(models.Appointment).filter(models.Appointment.status == "Waiting").count(),
        "unpaid_bills": db.query(models.Bill).filter(models.Bill.payment_status == "Unpaid").count(),
    }

@app.get("/api/patients", response_model=list[schemas.PatientOut])
def list_patients(q: str = "", db: Session = Depends(get_db)):
    query = db.query(models.Patient)
    if q:
        query = query.filter(models.Patient.full_name.ilike(f"%{q}%"))
    return query.order_by(models.Patient.id.desc()).all()

@app.post("/api/patients", response_model=schemas.PatientOut, status_code=201)
def create_patient(payload: schemas.PatientCreate, db: Session = Depends(get_db)):
    patient = models.Patient(patient_code=f"PAT-{uuid4().hex[:6].upper()}", **payload.model_dump())
    db.add(patient); db.commit(); db.refresh(patient)
    return patient

@app.get("/api/doctors", response_model=list[schemas.DoctorOut])
def list_doctors(db: Session = Depends(get_db)):
    return db.query(models.Doctor).order_by(models.Doctor.full_name).all()

@app.get("/api/appointments", response_model=list[schemas.AppointmentOut])
def list_appointments(db: Session = Depends(get_db)):
    return db.query(models.Appointment).options(
        joinedload(models.Appointment.patient), joinedload(models.Appointment.doctor)
    ).order_by(models.Appointment.visit_date.desc(), models.Appointment.visit_time).all()

@app.post("/api/appointments", response_model=schemas.AppointmentOut, status_code=201)
async def create_appointment(payload: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    if not db.get(models.Patient, payload.patient_id):
        raise HTTPException(404, "Patient not found")
    if not db.get(models.Doctor, payload.doctor_id):
        raise HTTPException(404, "Doctor not found")
    appointment = models.Appointment(
        appointment_code=f"APT-{uuid4().hex[:6].upper()}",
        status="Waiting", **payload.model_dump()
    )
    db.add(appointment); db.commit(); db.refresh(appointment)
    result = db.query(models.Appointment).options(
        joinedload(models.Appointment.patient), joinedload(models.Appointment.doctor)
    ).filter(models.Appointment.id == appointment.id).first()
    await manager.broadcast({"type": "appointment_created", "appointment_id": appointment.id})
    return result

@app.patch("/api/appointments/{appointment_id}/status", response_model=schemas.AppointmentOut)
async def update_appointment_status(appointment_id: int, status: str, db: Session = Depends(get_db)):
    allowed = {"Waiting", "In Consultation", "Completed", "Cancelled"}
    if status not in allowed:
        raise HTTPException(400, f"Status must be one of: {', '.join(sorted(allowed))}")
    appointment = db.query(models.Appointment).options(
        joinedload(models.Appointment.patient), joinedload(models.Appointment.doctor)
    ).filter(models.Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(404, "Appointment not found")
    appointment.status = status
    db.commit(); db.refresh(appointment)
    await manager.broadcast({"type": "appointment_status_changed", "appointment_id": appointment.id, "status": status})
    return appointment

@app.get("/api/bills", response_model=list[schemas.BillOut])
def list_bills(db: Session = Depends(get_db)):
    return db.query(models.Bill).order_by(models.Bill.id.desc()).all()

@app.post("/api/bills", response_model=schemas.BillOut, status_code=201)
def create_bill(payload: schemas.BillCreate, db: Session = Depends(get_db)):
    if not db.get(models.Patient, payload.patient_id):
        raise HTTPException(404, "Patient not found")
    if payload.payment_status not in {"Paid", "Unpaid"}:
        raise HTTPException(400, "Payment status must be Paid or Unpaid")
    bill = models.Bill(bill_code=f"BILL-{uuid4().hex[:6].upper()}", **payload.model_dump())
    db.add(bill); db.commit(); db.refresh(bill)
    return bill

@app.websocket("/ws/updates")
async def websocket_updates(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
