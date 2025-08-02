from pydantic import BaseModel, EmailStr
from datetime import date, time
from typing import Optional, List

class AppointmentRequest(BaseModel):
    patient_email: EmailStr
    patient_name: str
    symptoms: str
    preferred_date: Optional[date] = None

class OllamaResponse(BaseModel):
    urgency: str
    specialty: str
    duration: int
    initial_assessment: str

class DoctorAvailability(BaseModel):
    doctor_id: int
    doctor_name: str
    specialty: str
    date: date
    time_slot: time
    
class AppointmentConfirmation(BaseModel):
    request_id: int
    selected_slot: dict