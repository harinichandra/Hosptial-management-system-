from datetime import date, timedelta
from app.database import Base, engine, SessionLocal
from app import models

Base.metadata.create_all(bind=engine)
db = SessionLocal()
try:
    if db.query(models.Doctor).count() == 0:
        doctors = [
            models.Doctor(doctor_code="DOC-1001", full_name="Dr. Ananya Kumar", specialization="Cardiology", phone="9876501001", room="101", availability="Available"),
            models.Doctor(doctor_code="DOC-1002", full_name="Dr. Rahul Menon", specialization="General Medicine", phone="9876501002", room="102", availability="Available"),
            models.Doctor(doctor_code="DOC-1003", full_name="Dr. Priya Raman", specialization="Orthopedics", phone="9876501003", room="201", availability="On Break"),
            models.Doctor(doctor_code="DOC-1004", full_name="Dr. Karthik Iyer", specialization="Pediatrics", phone="9876501004", room="202", availability="Available"),
        ]
        db.add_all(doctors)
    db.commit()
    if db.query(models.Patient).count() == 0:
        patients = [
            models.Patient(patient_code="PAT-1001", full_name="Arun Kumar", age=32, gender="Male", phone="9876543210", email="arun.demo@example.com", blood_group="O+"),
            models.Patient(patient_code="PAT-1002", full_name="Meena Devi", age=27, gender="Female", phone="9876543211", email="meena.demo@example.com", blood_group="B+"),
            models.Patient(patient_code="PAT-1003", full_name="Vijay Raj", age=45, gender="Male", phone="9876543212", email="vijay.demo@example.com", blood_group="A+"),
            models.Patient(patient_code="PAT-1004", full_name="Nila S", age=8, gender="Female", phone="9876543213", email="nila.demo@example.com", blood_group="AB+"),
        ]
        db.add_all(patients); db.commit()
    if db.query(models.Appointment).count() == 0:
        ps = db.query(models.Patient).order_by(models.Patient.id).all()
        ds = db.query(models.Doctor).order_by(models.Doctor.id).all()
        appts = [
            models.Appointment(appointment_code="APT-2001", patient_id=ps[0].id, doctor_id=ds[0].id, visit_date=date.today(), visit_time="09:30", reason="Routine check-up", status="Waiting"),
            models.Appointment(appointment_code="APT-2002", patient_id=ps[1].id, doctor_id=ds[1].id, visit_date=date.today(), visit_time="10:00", reason="Fever consultation", status="In Consultation"),
            models.Appointment(appointment_code="APT-2003", patient_id=ps[2].id, doctor_id=ds[2].id, visit_date=date.today(), visit_time="10:30", reason="Knee pain review", status="Waiting"),
            models.Appointment(appointment_code="APT-2004", patient_id=ps[3].id, doctor_id=ds[3].id, visit_date=date.today()+timedelta(days=1), visit_time="11:00", reason="General consultation", status="Completed"),
        ]
        db.add_all(appts)
    if db.query(models.Bill).count() == 0:
        p = db.query(models.Patient).first()
        db.add(models.Bill(bill_code="BILL-3001", patient_id=p.id, description="Consultation fee", amount=500, payment_status="Paid"))
        db.add(models.Bill(bill_code="BILL-3002", patient_id=p.id, description="Diagnostic services", amount=1200, payment_status="Unpaid"))
    db.commit()
    print("Demo seed completed. Sample records are ready.")
finally:
    db.close()
