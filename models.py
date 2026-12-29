from datetime import date, datetime
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from .database import Base

class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True, index=True)
    patient_code = Column(String(20), unique=True, index=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)
    phone = Column(String(30), nullable=False)
    email = Column(String(120), default="")
    blood_group = Column(String(5), default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    appointments = relationship("Appointment", back_populates="patient")

class Doctor(Base):
    __tablename__ = "doctors"
    id = Column(Integer, primary_key=True, index=True)
    doctor_code = Column(String(20), unique=True, index=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    specialization = Column(String(100), nullable=False)
    phone = Column(String(30), default="")
    room = Column(String(20), default="")
    availability = Column(String(30), default="Available")
    appointments = relationship("Appointment", back_populates="doctor")

class Appointment(Base):
    __tablename__ = "appointments"
    id = Column(Integer, primary_key=True, index=True)
    appointment_code = Column(String(24), unique=True, index=True, nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    visit_date = Column(Date, nullable=False)
    visit_time = Column(String(10), nullable=False)
    reason = Column(String(200), default="")
    status = Column(String(30), default="Waiting")
    created_at = Column(DateTime, default=datetime.utcnow)
    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")

class Bill(Base):
    __tablename__ = "bills"
    id = Column(Integer, primary_key=True, index=True)
    bill_code = Column(String(24), unique=True, index=True, nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    description = Column(String(200), nullable=False)
    amount = Column(Float, nullable=False)
    payment_status = Column(String(20), default="Unpaid")
    created_at = Column(DateTime, default=datetime.utcnow)
    patient = relationship("Patient")
