CREATE DATABASE medical_scheduler;

CREATE TABLE doctors (
    doctor_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    specialty VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE doctor_availability (
    availability_id SERIAL PRIMARY KEY,
    doctor_id INT REFERENCES doctors(doctor_id),
    date DATE NOT NULL,
    time_slot TIME NOT NULL,
    is_booked BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE appointment_requests (
    request_id SERIAL PRIMARY KEY,
    patient_email VARCHAR(100) NOT NULL,
    patient_name VARCHAR(100),
    symptoms TEXT NOT NULL,
    preferred_date DATE,
    urgency_level VARCHAR(20),
    suggested_specialty VARCHAR(50),
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE appointments (
    appointment_id SERIAL PRIMARY KEY,
    request_id INT REFERENCES appointment_requests(request_id),
    patient_email VARCHAR(100) NOT NULL,
    patient_name VARCHAR(100),
    doctor_id INT REFERENCES doctors(doctor_id),
    appointment_date DATE NOT NULL,
    appointment_time TIME NOT NULL,
    duration_minutes INT DEFAULT 30,
    symptoms TEXT,
    status VARCHAR(20) DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


INSERT INTO doctors (name, email, specialty, phone) VALUES
('Dr. John Smith', 'smith@clinic.com', 'General Physician', '123-456-7890'),
('Dr. Sarah Johnson', 'johnson@clinic.com', 'General Physician', '123-456-7891'),
('Dr. Michael Davis', 'davis@clinic.com', 'Cardiologist', '123-456-7892'),
('Dr. Emily Brown', 'brown@clinic.com', 'Dermatologist', '123-456-7893'),
('Dr. Robert Wilson', 'wilson@clinic.com', 'Pediatrician', '123-456-7894');


DO $$
DECLARE
    doc_id INT;
    date_var DATE;
    time_var TIME;
BEGIN
    FOR doc_id IN SELECT doctor_id FROM doctors LOOP
        FOR i IN 0..6 LOOP
            date_var := CURRENT_DATE + i;
            IF EXTRACT(DOW FROM date_var) NOT IN (0, 6) THEN
                -- Morning slots
                FOR j IN 0..3 LOOP
                    time_var := TIME '09:00:00' + (j * INTERVAL '30 minutes');
                    INSERT INTO doctor_availability (doctor_id, date, time_slot, is_booked)
                    VALUES (doc_id, date_var, time_var, FALSE);
                END LOOP;
                -- Afternoon slots
                FOR j IN 0..3 LOOP
                    time_var := TIME '14:00:00' + (j * INTERVAL '30 minutes');
                    INSERT INTO doctor_availability (doctor_id, date, time_slot, is_booked)
                    VALUES (doc_id, date_var, time_var, FALSE);
                END LOOP;
            END IF;
        END LOOP;
    END LOOP;
END $$;