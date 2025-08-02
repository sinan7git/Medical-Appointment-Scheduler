const API_URL = 'http://localhost:8000';
const N8N_WEBHOOK_URL = 'http://localhost:5678/webhook/appointment';

let currentRequestId = null;
let selectedSlot = null;

document.getElementById('preferredDate').min = new Date().toISOString().split('T')[0];

document.getElementById('appointmentForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const submitButton = document.getElementById('submitButton');
    const alertContainer = document.getElementById('alertContainer');
    
    alertContainer.innerHTML = '';
    
    const formData = {
        patient_name: document.getElementById('patientName').value,
        patient_email: document.getElementById('patientEmail').value,
        symptoms: document.getElementById('symptoms').value,
        preferred_date: document.getElementById('preferredDate').value || null
    };
    
    submitButton.disabled = true;
    submitButton.innerHTML = '<div class="spinner" style="width: 20px; height: 20px; display: inline-block;"></div> Processing...';
    
    try {
        const response = await fetch(N8N_WEBHOOK_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        if (!response.ok) {
            throw new Error('Failed to submit request');
        }
        
        const data = await response.json();
        
        showAlert('success', 'Appointment request submitted successfully!');
        
        currentRequestId = data.request_id;
        
        displayResponse(data);
        
        document.getElementById('appointmentForm').reset();
        
    } catch (error) {
        console.error('Error:', error);
        showAlert('error', 'Failed to submit appointment request. Please try again.');
    } finally {
        submitButton.disabled = false;
        submitButton.innerHTML = 'Request Appointment';
    }
});

function showAlert(type, message) {
    const alertContainer = document.getElementById('alertContainer');
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;
    alertContainer.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

function displayResponse(data) {
    const responseContainer = document.getElementById('responseContainer');
    const responseMessage = document.getElementById('responseMessage');
    const slotsContainer = document.getElementById('slotsContainer');
    const slotsList = document.getElementById('slotsList');
    
    responseContainer.style.display = 'block';
    
    
    responseMessage.textContent = data.message;
    
    
    if (data.available_slots && data.available_slots.length > 0) {
        slotsContainer.style.display = 'block';
        slotsList.innerHTML = '';
        
        data.available_slots.forEach((slot, index) => {
            const slotDiv = document.createElement('div');
            slotDiv.className = 'slot-item';
            slotDiv.dataset.slotIndex = index;
            
            const date = new Date(slot.date);
            const dateStr = date.toLocaleDateString('en-US', { 
                weekday: 'long', 
                year: 'numeric', 
                month: 'long', 
                day: 'numeric' 
            });
            
            slotDiv.innerHTML = `
                <div class="doctor-name">${slot.doctor_name} - ${slot.specialty}</div>
                <div class="slot-time">${dateStr} at ${formatTime(slot.time_slot)}</div>
            `;
            
            slotDiv.addEventListener('click', () => selectSlot(slot, slotDiv));
            
            slotsList.appendChild(slotDiv);
        });
    }
}

function selectSlot(slot, slotElement) {
    
    document.querySelectorAll('.slot-item').forEach(item => {
        item.classList.remove('selected');
    });
    
    
    slotElement.classList.add('selected');
    selectedSlot = slot;
    
    
    const confirmButton = document.getElementById('confirmButton');
    confirmButton.style.display = 'block';
    confirmButton.onclick = confirmAppointment;
}

async function confirmAppointment() {
    if (!selectedSlot || !currentRequestId) {
        showAlert('error', 'Please select an appointment slot');
        return;
    }
    
    const confirmButton = document.getElementById('confirmButton');
    confirmButton.disabled = true;
    confirmButton.textContent = 'Confirming...';
    
    try {
        const response = await fetch(`${API_URL}/api/confirm-appointment`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                request_id: currentRequestId,
                selected_slot: selectedSlot
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to confirm appointment');
        }
        
        const data = await response.json();
        
        showAlert('success', 'Appointment confirmed! You will receive a confirmation email shortly.');
        
        
        document.getElementById('slotsContainer').style.display = 'none';
        document.getElementById('responseMessage').textContent = 
            `Your appointment has been confirmed with ${selectedSlot.doctor_name} on ${formatDate(selectedSlot.date)} at ${formatTime(selectedSlot.time_slot)}.`;
        
    } catch (error) {
        console.error('Error:', error);
        showAlert('error', 'Failed to confirm appointment. Please try again.');
    } finally {
        confirmButton.disabled = false;
        confirmButton.textContent = 'Confirm Selected Appointment';
    }
}

function formatTime(timeStr) {
    const [hours, minutes] = timeStr.split(':');
    const hour = parseInt(hours);
    const ampm = hour >= 12 ? 'PM' : 'AM';
    const displayHour = hour % 12 || 12;
    return `${displayHour}:${minutes} ${ampm}`;
}

function formatDate(dateStr) {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { 
        weekday: 'long', 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    });
}