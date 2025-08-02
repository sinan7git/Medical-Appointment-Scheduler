# Medical Appointment Scheduler

An intelligent medical appointment scheduling system that uses AI to analyze patient symptoms and automatically match them with appropriate healthcare providers.

## Features

- 🤖 **AI-Powered Symptom Analysis**: Uses Ollama (smollm2:1.7b) to analyze patient symptoms and determine urgency levels
- 📅 **Smart Scheduling**: Automatically matches patients with appropriate specialists based on their symptoms
- 🔄 **Automated Workflow**: n8n orchestrates the entire appointment booking process
- 📧 **Email Notifications**: Automated appointment confirmations and reminders
- 🏥 **Multi-Provider Support**: Manages multiple doctors, specialties, and availability slots
- 💾 **PostgreSQL Database**: Robust data management for appointments and patient records

## Tech Stack

- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Backend**: Python (FastAPI)
- **AI/ML**: Ollama with smollm2:1.7b model
- **Workflow Automation**: n8n
- **Database**: PostgreSQL
- **API**: RESTful architecture

markdown# Medical Appointment Scheduler

An intelligent medical appointment scheduling system that uses AI to analyze patient symptoms and automatically match them with appropriate healthcare providers.

## Features

- 🤖 **AI-Powered Symptom Analysis**: Uses Ollama (LLaMA 3.2) to analyze patient symptoms and determine urgency levels
- 📅 **Smart Scheduling**: Automatically matches patients with appropriate specialists based on their symptoms
- 🔄 **Automated Workflow**: n8n orchestrates the entire appointment booking process
- 📧 **Email Notifications**: Automated appointment confirmations and reminders
- 🏥 **Multi-Provider Support**: Manages multiple doctors, specialties, and availability slots
- 💾 **PostgreSQL Database**: Robust data management for appointments and patient records

## Tech Stack

- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Backend**: Python (FastAPI)
- **AI/ML**: Ollama with LLaMA 3.2 model
- **Workflow Automation**: n8n
- **Database**: PostgreSQL
- **API**: RESTful architecture

## Architecture

Patient UI → n8n Webhook → Python API → Ollama AI → PostgreSQL
↓
Email Notification ← n8n

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 12+
- n8n
- Ollama