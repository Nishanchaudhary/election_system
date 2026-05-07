# 🗳️ Election Management System - Nepal

A comprehensive web-based election management system for conducting secure, transparent, and efficient digital elections. Built with Django and Tailwind CSS, featuring Unfold admin dashboard.

## 📋 Table of Contents

- [Features](#-features)
- [Technology Stack](#-technology-stack)
- [Installation Guide](#-installation-guide)
- [Configuration](#-configuration)
- [Running the Application](#-running-the-application)
- [Project Structure](#-project-structure)
- [User Roles](#-user-roles)
- [Features in Detail](#-features-in-detail)
- [API Endpoints](#-api-endpoints)
- [Screenshots](#-screenshots)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

## ✨ Features

### For Voters
- 📝 Easy online registration with citizenship verification
- 🔐 Secure login system
- 🗳️ Cast votes securely in active elections
- 📊 View real-time election results
- 📜 View voting history
- 👤 Profile management
- 📱 Mobile-responsive dashboard

### For Candidates
- 📝 Registration with party information
- 📄 Upload party symbols and election symbols
- 📝 Submit election manifesto
- 📊 Track voting results
- 📈 View performance analytics
- 👥 Profile management

### For Admins
- 👥 Manage users (voters, candidates)
- ✅ Verify voter and candidate registrations
- 🗓️ Create and manage elections
- 📊 Monitor voting progress
- 📈 View comprehensive reports
- 🔒 Secure admin dashboard with Unfold

### System Features
- 🔒 Secure token-based voting system
- 📊 Real-time vote counting
- 🎨 Modern responsive design with Tailwind CSS
- 📱 Mobile-friendly interface
- 🔐 Role-based access control
- 📧 Email notifications
- 📸 Image upload for documents and profiles

## 🛠️ Technology Stack

### Backend
- **Django 6.0.4** - Web framework
- **Django Unfold** - Modern admin theme
- **SQLite/PostgreSQL** - Database (SQLite for development)
- **Django REST Framework** - API endpoints

### Frontend
- **Tailwind CSS** - Styling framework
- **Font Awesome** - Icons
- **JavaScript** - Interactive features

### Additional Libraries
- `django-phonenumber-field` - Phone number handling
- `Pillow` - Image processing
- `python-decouple` - Environment variables

## 📥 Installation Guide

### Prerequisites

Make sure you have the following installed:
- Python 3.12 or higher
- pip (Python package manager)
- Git
## Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/election-system-nepal.git
cd election-system-nepal

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt