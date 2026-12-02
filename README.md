# AI User Registration Agent

An AI-powered user registration system built with **Python, FastAPI, and MySQL**. The application allows users to register through a conversational interface using either text chat or voice input.

The system collects user information, validates registration details, performs OTP-based email verification, and securely stores user data in a MySQL database.

## 🚀 Project Overview

The AI User Registration Agent simplifies the traditional registration process by providing an interactive conversational experience.

Instead of filling out a traditional registration form, users can communicate with the AI agent through text or voice. The agent understands user input, collects the required information, and guides users through the registration and verification process.

## ✨ Key Features

- **AI-Powered Registration:** Conversational user registration.
- **Chat-Based Interaction:** Users can provide registration details through text.
- **Voice-Based Interaction:** Supports voice input for a hands-free registration experience.
- **Natural Language Processing:** Understands user responses and identifies registration information.
- **OTP Authentication:** Sends a one-time password to the user's email for verification.
- **Email Verification:** Validates users through OTP authentication.
- **MySQL Integration:** Stores user information in a relational database.
- **RESTful APIs:** Backend APIs built using FastAPI.
- **Modular Architecture:** Designed for future AI agent integrations.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| MySQL | Database management |
| SQLAlchemy | ORM and database operations |
| Pydantic | Data validation |
| OpenAI API | AI-powered conversational processing |
| SMTP | OTP email delivery |
| Uvicorn | ASGI application server |
| Speech Recognition | Voice input processing |

## 📁 Project Structure

```text
ai-user-registration-agent/
│
├── app/
│   ├── main.py
│   │
│   ├── api/
│   │   └── registration.py
│   │
│   ├── agents/
│   │   └── registration_agent.py
│   │
│   ├── models/
│   │   └── user.py
│   │
│   ├── schemas/
│   │   └── registration.py
│   │
│   ├── services/
│   │   ├── user_service.py
│   │   ├── email_service.py
│   │   └── otp_service.py
│   │
│   ├── database/
│   │   └── connection.py
│   │
│   └── config.py
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: This is a suggested modular structure. Adjust the folder names and files to match the actual implementation.*

## ⚙️ Prerequisites

Before getting started, make sure you have installed:

- Python 3.11 or later
- MySQL Server
- pip
- OpenAI API Key
- SMTP email credentials

## 📥 Installation

### 1. Clone the Repository

```bash
git clone <your-repository-url>
```

Navigate to the project directory:

```bash
cd ai-user-registration-agent
```

### 2. Create a Virtual Environment

```bash
python3 -m venv myenv
```

Activate the virtual environment:

**Linux / macOS:**

```bash
source myenv/bin/activate
```

**Windows:**

```bash
myenv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
# Application
APP_NAME=AI User Registration Agent
DEBUG=True

# Database Configuration
DATABASE_URL=mysql+pymysql://username:password@localhost/database_name

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key

# SMTP Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_FROM_EMAIL=your_email@gmail.com
```

**Important:** Replace the placeholder values with your actual credentials. Never commit your `.env` file or expose API keys and SMTP passwords in public repositories.

### 5. Configure MySQL Database

Create a MySQL database:

```sql
CREATE DATABASE ai_registration_db;
```

Update the database connection details in your `.env` file.

Ensure that the required database tables are created using your SQLAlchemy models or migration scripts.

## ▶️ Running the Application

Start the FastAPI development server:

```bash
uvicorn app.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

### API Documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## 🔄 Registration Workflow

1. User initiates registration through chat or voice.
2. AI agent interacts with the user.
3. Agent collects required registration details.
4. User information is validated.
5. System generates an OTP.
6. OTP is sent to the user's registered email address.
7. User submits the OTP for verification.
8. System validates the OTP.
9. Upon successful verification, user information is saved in MySQL.
10. Registration confirmation is returned to the user.

## 🔐 Security Considerations

- Store API keys and credentials in environment variables.
- Never expose SMTP passwords or database credentials.
- Apply OTP expiration and retry limits.
- Hash passwords before storing them.
- Validate and sanitize user input.
- Use HTTPS in production.
- Implement authentication and authorization where required.

## 🧪 Testing

Run automated tests using:

```bash
pytest
```

*Note: This command assumes that pytest and project tests have been configured.*

## 🔮 Future Enhancements

- Multiple specialized AI agents.
- Voice-based conversational registration.
- Multilingual support.
- WhatsApp integration.
- SMS-based OTP authentication.
- User profile management.
- Admin dashboard.
- Integration with external CRM platforms.
- Advanced AI intent detection and conversation management.

## 👨‍💻 Development

This project follows a modular backend architecture to make it easier to extend the registration workflow and integrate additional AI-powered services.

## 📄 License

This project is currently under development. License details can be added when the project is ready for distribution.
