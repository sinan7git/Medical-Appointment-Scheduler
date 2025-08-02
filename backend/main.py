from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import json
from datetime import datetime, date, timedelta
from typing import List
import os

from database import db
from models import AppointmentRequest, DoctorAvailability, AppointmentConfirmation

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

def analyze_symptoms_with_ollama(symptoms: str) -> dict:
    """Use Ollama to analyze symptoms and determine urgency and specialty needed"""
    
    prompt = f"""You are a medical triage assistant. Analyze these symptoms and provide:
1. Urgency level (emergency/urgent/routine)
2. Recommended medical specialty (General Physician/Cardiologist/Dermatologist/Pediatrician/etc)
3. Recommended appointment duration in minutes (15/30/45/60)
4. Brief initial assessment

Symptoms: {symptoms}

Respond in JSON format:
{{
    "urgency": "routine",
    "specialty": "General Physician",
    "duration": 30,
    "initial_assessment": "Brief description"
}}
"""
    
    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": "smollm2:1.7b",
                "prompt": prompt,
                "stream": False,
                "format": "json"
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            return json.loads(result['response'])
        else:
            return {
                "urgency": "routine",
                "specialty": "General Physician",
                "duration": 30,
                "initial_assessment": "Please see a general physician for evaluation"
            }
    except Exception as e:
        print(f"Ollama error: {e}")
        return {
            "urgency": "routine",
            "specialty": "General Physician",
            "duration": 30,
            "initial_assessment": "Please see a general physician for evaluation"
        }

def get_available_slots(specialty: str, preferred_date: date = None) -> List[dict]:
    
    if not preferred_date:
        preferred_date = date.today()
    
    end_date = preferred_date + timedelta(days=7)
    
    query = """
        SELECT 
            da.availability_id,
            da.doctor_id,
            d.name as doctor_name,
            d.specialty,
            da.date,
            da.time_slot
        FROM doctor_availability da
        JOIN doctors d ON da.doctor_id = d.doctor_id
        WHERE d.specialty = %s
        AND da.date >= %s
        AND da.date <= %s
        AND da.is_booked = FALSE
        ORDER BY da.date, da.time_slot
        LIMIT 10
    """
    
    return db.execute_query(query, (specialty, preferred_date, end_date))


def generate_appointment_message_with_ollama(patient_name: str, slots: List[dict], assessment: str) -> str:
    
    slots_text = "\n".join([
        f"- {slot['doctor_name']} on {slot['date']} at {slot['time_slot']}"
        for slot in slots[:3]
    ])
    
    prompt = f"""Create a friendly, professional email message for a patient appointment request.

Patient Name: {patient_name}
Initial Assessment: {assessment}
Available Appointment Slots:
{slots_text}

The message should:
1. Acknowledge their request
2. Briefly mention the assessment
3. Present the available slots clearly
4. Ask them to confirm their preferred slot
5. Include next steps

Keep it warm, professional, and under 150 words."""

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": "smollm2:1.7b",
                "prompt": prompt,
                "stream": False
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['response']
        else:
            return f"Dear {patient_name}, we have received your appointment request. Please choose from the available slots."
    except:
        return f"Dear {patient_name}, we have received your appointment request. Please choose from the available slots."

@app.get("/")
async def root():
    return {"message": "Medical Appointment Scheduler API"}


@app.post("/api/appointment-request")
async def create_appointment_request(request: AppointmentRequest):
    
    try:
        analysis = analyze_symptoms_with_ollama(request.symptoms)
        
        insert_query = """
            INSERT INTO appointment_requests 
            (patient_email, patient_name, symptoms, preferred_date, urgency_level, suggested_specialty, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'pending')
            RETURNING request_id
        """
        
        result = db.execute_one(
            insert_query,
            (
                request.patient_email,
                request.patient_name,
                request.symptoms,
                request.preferred_date,
                analysis['urgency'],
                analysis['specialty']
            )
        )
        
        request_id = result if isinstance(result, int) else result['request_id']
        
        available_slots = get_available_slots(
            analysis['specialty'],
            request.preferred_date or date.today()
        )
        
        if not available_slots:
            raise HTTPException(status_code=404, detail="No available slots found")
        

        message = generate_appointment_message_with_ollama(
            request.patient_name,
            available_slots,
            analysis['initial_assessment']
        )
        
        return {
            "success": True,
            "request_id": request_id,
            "analysis": analysis,
            "available_slots": available_slots[:5],  # Return top 5 slots
            "message": message
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/confirm-appointment")
async def confirm_appointment(confirmation: AppointmentConfirmation):
    
    try:
        request_query = "SELECT * FROM appointment_requests WHERE request_id = %s"
        request_details = db.execute_one(request_query, (confirmation.request_id,))
        
        if not request_details:
            raise HTTPException(status_code=404, detail="Request not found")
        
        update_slot = """
            UPDATE doctor_availability 
            SET is_booked = TRUE 
            WHERE availability_id = %s
            RETURNING doctor_id, date, time_slot
        """
        
        slot_details = db.execute_one(update_slot, (confirmation.selected_slot['availability_id'],))

# If it returns tuple (doctor_id, date, time_slot)
        if isinstance(slot_details, tuple):
            doctor_id, slot_date, slot_time = slot_details
        elif isinstance(slot_details, dict):
            doctor_id = slot_details.get('doctor_id')
            slot_date = slot_details.get('date')
            slot_time = slot_details.get('time_slot')
        else:
            raise HTTPException(status_code=500, detail="Unexpected DB return type")

        
        create_appointment = """
            INSERT INTO appointments 
            (request_id, patient_email, patient_name, doctor_id, appointment_date, appointment_time, symptoms)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING appointment_id
        """
        
        appointment = db.execute_one(
            create_appointment,
            (
                confirmation.request_id,
                request_details['patient_email'],
                request_details['patient_name'],
                doctor_id,
                slot_date,
                slot_time,
                request_details['symptoms']
            )
        )
        
        db.execute_query(
            "UPDATE appointment_requests SET status = 'confirmed' WHERE request_id = %s",
            (confirmation.request_id,)
        )
        
        return {
            "success": True,
            "appointment_id": appointment['appointment_id'],
            "message": "Appointment confirmed successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/appointments/{email}")
async def get_appointments(email: str):
    
    query = """
        SELECT 
            a.appointment_id,
            a.appointment_date,
            a.appointment_time,
            a.symptoms,
            a.status,
            d.name as doctor_name,
            d.specialty
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.doctor_id
        WHERE a.patient_email = %s
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
    """
    
    appointments = db.execute_query(query, (email,))
    return {"appointments": appointments}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)