from datetime import date
from decimal import Decimal, InvalidOperation
from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from database import Base, engine, get_db
import models

app = FastAPI(title="CarePoint Hospital Management")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

def page(request, name, **context):
    return templates.TemplateResponse(request=request, name=name, context=context)

@app.get("/")
def dashboard(request: Request, db: Session = Depends(get_db)):
    stats = {
        "patients": db.query(models.Patient).count(),
        "doctors": db.query(models.Doctor).count(),
        "appointments": db.query(models.Appointment).count(),
        "unpaid": db.query(models.Bill).filter(models.Bill.status == "Unpaid").count(),
    }
    appointments = (db.query(models.Appointment)
        .options(joinedload(models.Appointment.patient), joinedload(models.Appointment.doctor))
        .order_by(models.Appointment.appointment_date.desc(), models.Appointment.id.desc())
        .limit(6).all())
    return page(request, "dashboard.html", stats=stats, appointments=appointments, today=date.today())

# PATIENTS
@app.get("/patients")
def patients(request: Request, db: Session = Depends(get_db)):
    return page(request, "patients.html", patients=db.query(models.Patient).order_by(models.Patient.id.desc()).all())

@app.get("/patients/new")
def patient_new(request: Request):
    return page(request, "patient_form.html", patient=None)

@app.post("/patients/new")
def patient_create(full_name: str = Form(...), age: int = Form(...), gender: str = Form(...),
                   phone: str = Form(...), email: str = Form(""), address: str = Form(""),
                   db: Session = Depends(get_db)):
    if age < 0 or age > 120:
        raise HTTPException(400, "Please enter a valid age.")
    db.add(models.Patient(full_name=full_name.strip(), age=age, gender=gender,
                          phone=phone.strip(), email=email.strip() or None, address=address.strip() or None))
    db.commit()
    return RedirectResponse("/patients", status_code=303)

@app.get("/patients/{patient_id}/edit")
def patient_edit(request: Request, patient_id: int, db: Session = Depends(get_db)):
    patient = db.get(models.Patient, patient_id)
    if not patient: raise HTTPException(404, "Patient not found")
    return page(request, "patient_form.html", patient=patient)

@app.post("/patients/{patient_id}/edit")
def patient_update(patient_id: int, full_name: str = Form(...), age: int = Form(...),
                   gender: str = Form(...), phone: str = Form(...), email: str = Form(""),
                   address: str = Form(""), db: Session = Depends(get_db)):
    patient = db.get(models.Patient, patient_id)
    if not patient: raise HTTPException(404, "Patient not found")
    patient.full_name, patient.age, patient.gender = full_name.strip(), age, gender
    patient.phone, patient.email, patient.address = phone.strip(), email.strip() or None, address.strip() or None
    db.commit()
    return RedirectResponse("/patients", status_code=303)

@app.post("/patients/{patient_id}/delete")
def patient_delete(patient_id: int, db: Session = Depends(get_db)):
    patient = db.get(models.Patient, patient_id)
    if not patient: raise HTTPException(404, "Patient not found")
    if patient.appointments or patient.bills:
        raise HTTPException(400, "Cannot delete this patient while appointments or bills are linked.")
    db.delete(patient); db.commit()
    return RedirectResponse("/patients", status_code=303)

# DOCTORS
@app.get("/doctors")
def doctors(request: Request, db: Session = Depends(get_db)):
    return page(request, "doctors.html", doctors=db.query(models.Doctor).order_by(models.Doctor.id.desc()).all())

@app.get("/doctors/new")
def doctor_new(request: Request):
    return page(request, "doctor_form.html", doctor=None)

@app.post("/doctors/new")
def doctor_create(full_name: str = Form(...), specialization: str = Form(...),
                  phone: str = Form(...), email: str = Form(""),
                  consultation_fee: Decimal = Form(...), db: Session = Depends(get_db)):
    db.add(models.Doctor(full_name=full_name.strip(), specialization=specialization.strip(),
                         phone=phone.strip(), email=email.strip() or None,
                         consultation_fee=consultation_fee))
    db.commit()
    return RedirectResponse("/doctors", status_code=303)

@app.get("/doctors/{doctor_id}/edit")
def doctor_edit(request: Request, doctor_id: int, db: Session = Depends(get_db)):
    doctor = db.get(models.Doctor, doctor_id)
    if not doctor: raise HTTPException(404, "Doctor not found")
    return page(request, "doctor_form.html", doctor=doctor)

@app.post("/doctors/{doctor_id}/edit")
def doctor_update(doctor_id: int, full_name: str = Form(...), specialization: str = Form(...),
                  phone: str = Form(...), email: str = Form(""),
                  consultation_fee: Decimal = Form(...), db: Session = Depends(get_db)):
    doctor = db.get(models.Doctor, doctor_id)
    if not doctor: raise HTTPException(404, "Doctor not found")
    doctor.full_name, doctor.specialization = full_name.strip(), specialization.strip()
    doctor.phone, doctor.email = phone.strip(), email.strip() or None
    doctor.consultation_fee = consultation_fee
    db.commit()
    return RedirectResponse("/doctors", status_code=303)

@app.post("/doctors/{doctor_id}/delete")
def doctor_delete(doctor_id: int, db: Session = Depends(get_db)):
    doctor = db.get(models.Doctor, doctor_id)
    if not doctor: raise HTTPException(404, "Doctor not found")
    if doctor.appointments:
        raise HTTPException(400, "Cannot delete a doctor who has appointments.")
    db.delete(doctor); db.commit()
    return RedirectResponse("/doctors", status_code=303)

# APPOINTMENTS
@app.get("/appointments")
def appointments(request: Request, db: Session = Depends(get_db)):
    items = db.query(models.Appointment).options(joinedload(models.Appointment.patient),
        joinedload(models.Appointment.doctor)).order_by(models.Appointment.appointment_date.desc()).all()
    return page(request, "appointments.html", appointments=items)

@app.get("/appointments/new")
def appointment_new(request: Request, db: Session = Depends(get_db)):
    return page(request, "appointment_form.html", patients=db.query(models.Patient).all(),
                doctors=db.query(models.Doctor).all(), appointment=None)

@app.post("/appointments/new")
def appointment_create(patient_id: int = Form(...), doctor_id: int = Form(...),
                       appointment_date: date = Form(...), appointment_time: str = Form(...),
                       reason: str = Form(""), status: str = Form("Scheduled"),
                       db: Session = Depends(get_db)):
    if not db.get(models.Patient, patient_id) or not db.get(models.Doctor, doctor_id):
        raise HTTPException(400, "Select a valid patient and doctor.")
    db.add(models.Appointment(patient_id=patient_id, doctor_id=doctor_id,
        appointment_date=appointment_date, appointment_time=appointment_time,
        reason=reason.strip() or None, status=status))
    db.commit()
    return RedirectResponse("/appointments", status_code=303)

@app.post("/appointments/{appointment_id}/status")
def appointment_status(appointment_id: int, status: str = Form(...), db: Session = Depends(get_db)):
    item = db.get(models.Appointment, appointment_id)
    if not item: raise HTTPException(404, "Appointment not found")
    if status not in ["Scheduled", "Completed", "Cancelled"]:
        raise HTTPException(400, "Invalid status")
    item.status = status; db.commit()
    return RedirectResponse("/appointments", status_code=303)

@app.post("/appointments/{appointment_id}/delete")
def appointment_delete(appointment_id: int, db: Session = Depends(get_db)):
    item = db.get(models.Appointment, appointment_id)
    if item: db.delete(item); db.commit()
    return RedirectResponse("/appointments", status_code=303)

# BILLING
@app.get("/billing")
def billing(request: Request, db: Session = Depends(get_db)):
    bills = db.query(models.Bill).options(joinedload(models.Bill.patient)).order_by(models.Bill.id.desc()).all()
    return page(request, "billing.html", bills=bills)

@app.get("/billing/new")
def bill_new(request: Request, db: Session = Depends(get_db)):
    return page(request, "bill_form.html", patients=db.query(models.Patient).all())

@app.post("/billing/new")
def bill_create(patient_id: int = Form(...), description: str = Form(...),
                amount: Decimal = Form(...), bill_date: date = Form(...),
                status: str = Form("Unpaid"), db: Session = Depends(get_db)):
    if not db.get(models.Patient, patient_id): raise HTTPException(400, "Select a valid patient.")
    if amount < 0: raise HTTPException(400, "Amount cannot be negative.")
    db.add(models.Bill(patient_id=patient_id, description=description.strip(),
                       amount=amount, bill_date=bill_date, status=status))
    db.commit()
    return RedirectResponse("/billing", status_code=303)

@app.post("/billing/{bill_id}/status")
def bill_status(bill_id: int, status: str = Form(...), db: Session = Depends(get_db)):
    bill = db.get(models.Bill, bill_id)
    if not bill: raise HTTPException(404, "Bill not found")
    if status not in ["Paid", "Unpaid"]: raise HTTPException(400, "Invalid status")
    bill.status = status; db.commit()
    return RedirectResponse("/billing", status_code=303)

@app.post("/billing/{bill_id}/delete")
def bill_delete(bill_id: int, db: Session = Depends(get_db)):
    bill = db.get(models.Bill, bill_id)
    if bill: db.delete(bill); db.commit()
    return RedirectResponse("/billing", status_code=303)
