
import json
import re

from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.config import settings

from app.database.connection import (
    Base,
    engine,
    get_db
)

from app.models.user import (
    User,
    OTPCode,
    RegistrationSession
)

from app.schemas.registration import (
    ChatRequest,
    ChatResponse,
    AgentChatRequest
)

from app.services.agent_manager import AgentManager

from app.services.otp_service import (
    create_and_send_otp,
    verify_otp
)

from app.services.user_service import (
    register_user
)


# --------------------------------------------------
# Application initialization
# --------------------------------------------------

app = FastAPI(
    title=settings.APP_NAME,
    description="Multi-Agent AI User Registration Platform",
    version="1.0.0"
)


# Initialize database tables
Base.metadata.create_all(bind=engine)


# Initialize Agent Manager
agent_manager = AgentManager()


# Mount frontend
app.mount(
    "/ui",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def get_registration_session(db: Session, session_id: str):

    session = db.query(
        RegistrationSession
    ).filter(
        RegistrationSession.session_id == session_id
    ).with_for_update().first()

    if not session:

        session = RegistrationSession(
            session_id=session_id,
            details="{}",
            status="collecting"
        )

        db.add(session)
        db.commit()
        db.refresh(session)

    return session


def save_session(
    db: Session,
    session,
    details: dict,
    status: str = None
):

    session.details = json.dumps(details)

    if status:
        session.status = status

    db.commit()
    db.refresh(session)


def extract_registration_details(
    agent,
    message: str,
    details: dict
):

    result = agent.process(
        message,
        details
    )

    required_keys = [
        "full_name",
        "email",
        "phone",
        "intent",
        "reply"
    ]

    if not isinstance(result, dict):
        raise ValueError("Invalid agent response")

    if not all(key in result for key in required_keys):
        raise ValueError("Agent response is missing required fields")

    for key in ["full_name", "email", "phone"]:

        value = result.get(key)

        if value is not None:

            if not isinstance(value, str):
                raise ValueError(f"Invalid {key}")

            value = value.strip()

            if value:
                details[key] = value

    return result


# --------------------------------------------------
# Home endpoint
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "AI Registration Agent is running",
        "version": "1.0.0",
        "status": "active"
    }


# --------------------------------------------------
# Agent management endpoints
# --------------------------------------------------

@app.get("/agents")
def get_agents():

    return {
        "available_agents": agent_manager.list_agents(),
        "default_agent": settings.DEFAULT_AGENT
    }


@app.post("/agent-chat")
def default_agent_chat(
    request: AgentChatRequest
):

    try:

        agent = agent_manager.get_agent(
            settings.DEFAULT_AGENT
        )

        return agent.process(
            request.message,
            request.context
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Agent processing failed"
        )


@app.post("/agents/{agent_name}/chat")
def selected_agent_chat(
    agent_name: str,
    request: AgentChatRequest
):

    try:

        agent = agent_manager.get_agent(
            agent_name
        )

        return agent.process(
            request.message,
            request.context
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Agent processing failed"
        )


# --------------------------------------------------
# Registration chat endpoint
# --------------------------------------------------

@app.post(
    "/chat",
    response_model=ChatResponse
)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    try:

        # Get registration agent
        agent = agent_manager.get_agent(
            "registration"
        )

        # Get or create registration session
        session = get_registration_session(
            db,
            request.session_id
        )

        details = json.loads(
            session.details or "{}"
        )

        message = request.message.strip()

        # --------------------------------------------------
        # STEP 1: Check completed registration
        # --------------------------------------------------

        if session.status == "registered":

            return ChatResponse(
                session_id=request.session_id,
                reply="Your account is already registered.",
                status=session.status,
                registration_data=details
            )

        # --------------------------------------------------
        # STEP 2: Handle cancelled registration
        # --------------------------------------------------

        if session.status == "cancelled":

            return ChatResponse(
                session_id=request.session_id,
                reply="This registration session was cancelled. Please start a new session.",
                status=session.status,
                registration_data=details
            )

        # --------------------------------------------------
        # STEP 3: Handle OTP verification
        # --------------------------------------------------

        if session.status == "awaiting_otp":

            if not re.fullmatch(r"\d{6}", message):

                reply = (
                    "Please enter the six-digit verification "
                    "code sent to your email."
                )

            else:

                valid = verify_otp(
                    db,
                    details["email"],
                    message
                )

                if not valid:

                    reply = (
                        "The verification code is invalid "
                        "or expired. Please try again."
                    )

                else:

                    try:

                        user = register_user(
                            db=db,
                            full_name=details["full_name"],
                            email=details["email"],
                            phone=details["phone"]
                        )

                        session.status = "registered"

                        db.commit()

                        reply = (
                            f"Congratulations {user.full_name}! "
                            "Your account has been created successfully."
                        )

                    except ValueError:

                        db.rollback()

                        session.status = "cancelled"

                        db.commit()

                        reply = (
                            "An account with this email "
                            "already exists."
                        )

                    except IntegrityError:

                        db.rollback()

                        session.status = "cancelled"

                        db.commit()

                        reply = (
                            "An account with this email "
                            "already exists."
                        )

            return ChatResponse(
                session_id=request.session_id,
                reply=reply,
                status=session.status,
                registration_data=details
            )

        # --------------------------------------------------
        # STEP 4: Handle registration confirmation
        # --------------------------------------------------

        if session.status == "awaiting_confirmation":

            normalized = message.lower().strip()

            if normalized in [
                "yes",
                "yes please",
                "confirm",
                "correct"
            ]:

                try:

                    create_and_send_otp(
                        db,
                        details["email"]
                    )

                    session.status = "awaiting_otp"

                    db.commit()

                    reply = (
                        "I've sent a six-digit verification "
                        "code to your email. Please enter it here."
                    )

                except Exception:

                    db.rollback()

                    reply = (
                        "I couldn't send the verification code. "
                        "Please try again."
                    )

            elif normalized in [
                "no",
                "cancel",
                "no thanks"
            ]:

                session.status = "cancelled"

                db.commit()

                reply = "Registration cancelled."

            else:

                result = extract_registration_details(
                    agent,
                    message,
                    details
                )

                missing = [
                    key for key in [
                        "full_name",
                        "email",
                        "phone"
                    ]
                    if not details.get(key)
                ]

                if missing:

                    questions = {
                        "full_name": "What is your full name?",
                        "email": "What is your email address?",
                        "phone": "What is your phone number?"
                    }

                    reply = questions[missing[0]]

                    save_session(
                        db,
                        session,
                        details,
                        "collecting"
                    )

                else:

                    save_session(
                        db,
                        session,
                        details,
                        "awaiting_confirmation"
                    )

                    reply = (
                        "Here are your updated registration details:\n"
                        f"Name: {details['full_name']}\n"
                        f"Email: {details['email']}\n"
                        f"Phone: {details['phone']}\n\n"
                        "Would you like me to create your account?"
                    )

            return ChatResponse(
                session_id=request.session_id,
                reply=reply,
                status=session.status,
                registration_data=details
            )

        # --------------------------------------------------
        # STEP 5: Extract information using AI
        # --------------------------------------------------

        result = extract_registration_details(
            agent,
            message,
            details
        )

        # --------------------------------------------------
        # STEP 6: Validate email
        # --------------------------------------------------

        if details.get("email"):

            email = details["email"].lower()

            email_pattern = (
                r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
            )

            if not re.match(
                email_pattern,
                email
            ):

                details.pop("email", None)

            else:

                details["email"] = email

        # --------------------------------------------------
        # STEP 7: Check required fields
        # --------------------------------------------------

        required_fields = [
            "full_name",
            "email",
            "phone"
        ]

        missing = [
            field
            for field in required_fields
            if not details.get(field)
        ]

        if missing:

            questions = {

                "full_name": "What is your full name?",

                "email": "What is your email address?",

                "phone": "What is your phone number?"

            }

            reply = questions[missing[0]]

            session_status = "collecting"

        else:

            # --------------------------------------------------
            # STEP 8: Check duplicate user
            # --------------------------------------------------

            existing_user = db.query(
                User
            ).filter(
                User.email == details["email"]
            ).first()

            if existing_user:

                reply = (
                    "An account with this email already exists. "
                    "Please provide another email address."
                )

                details.pop("email", None)

                session_status = "collecting"

            else:

                # --------------------------------------------------
                # STEP 9: Ask for confirmation
                # --------------------------------------------------

                reply = (
                    "Here are your registration details:\n"
                    f"Name: {details['full_name']}\n"
                    f"Email: {details['email']}\n"
                    f"Phone: {details['phone']}\n\n"
                    "Would you like me to create your account?"
                )

                session_status = "awaiting_confirmation"

        # --------------------------------------------------
        # STEP 10: Save conversation session
        # --------------------------------------------------

        save_session(
            db,
            session,
            details,
            session_status
        )

        return ChatResponse(
            session_id=request.session_id,
            reply=reply,
            status=session.status,
            registration_data=details
        )

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing registration."
        )


# --------------------------------------------------
# Application health check
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "ai_provider": settings.AI_PROVIDER,
        "available_agents": agent_manager.list_agents()
    }
