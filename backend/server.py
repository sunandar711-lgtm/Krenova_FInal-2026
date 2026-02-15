from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import jwt
import bcrypt
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET_KEY', 'litnum-ai-secret-key-2024')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Emergent LLM Key
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY', '')

# Create the main app
app = FastAPI(title="LitNum AI - Sistem Pembelajaran")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

security = HTTPBearer()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ===================== MODELS =====================

class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: str = Field(..., pattern="^(student|teacher|admin)$")

class UserCreate(UserBase):
    password: str
    subject: Optional[str] = None  # For teachers: IPA or Informatika

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    email: str
    name: str
    role: str
    subject: Optional[str] = None
    created_at: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class SubjectModel(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    code: str
    description: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class LearningMaterial(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    subject_id: str
    title: str
    content: str
    topic: str
    material_type: str = "literacy"  # literacy or numeracy
    created_by: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class LearningMaterialCreate(BaseModel):
    subject_id: str
    title: str
    content: str
    topic: str
    material_type: str = "literacy"

class Question(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    subject_id: str
    topic: str
    question_text: str
    options: List[str]
    correct_answer: int
    explanation: str
    difficulty: str = "medium"
    question_type: str = "literacy"  # literacy or numeracy
    created_by: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class QuestionCreate(BaseModel):
    subject_id: str
    topic: str
    question_text: str
    options: List[str]
    correct_answer: int
    explanation: str
    difficulty: str = "medium"
    question_type: str = "literacy"

class ChatMessage(BaseModel):
    message: str
    subject_id: str
    topic: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str

class PreAssessmentProgress(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    subject_id: str
    chat_interactions: int = 0
    practice_completed: int = 0
    practice_correct: int = 0
    readiness_score: float = 0.0
    is_ready: bool = False
    last_updated: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class PracticeSubmission(BaseModel):
    question_id: str
    answer: int

class AssessmentSession(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    subject_id: str
    started_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: Optional[str] = None
    answers: List[Dict[str, Any]] = []
    score: Optional[float] = None
    tab_violations: int = 0
    status: str = "in_progress"

class AssessmentAnswer(BaseModel):
    question_id: str
    answer: int

class TabViolation(BaseModel):
    session_id: str
    timestamp: str

class IntegrityLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    student_name: str
    session_id: str
    subject_id: str
    violation_type: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class StudentAnalysis(BaseModel):
    student_id: str
    student_name: str
    subject_id: str
    classification: str  # Low, Medium, High
    literacy_score: float
    numeracy_score: float
    recommendation: str  # Remedial, Reinforcement, Enrichment
    details: str

# ===================== HELPER FUNCTIONS =====================

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(user_id: str, role: str) -> str:
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(status_code=401, detail="Token tidak valid")
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="User tidak ditemukan")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token sudah expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token tidak valid")
    except Exception:
        raise HTTPException(status_code=401, detail="Autentikasi gagal")

# ===================== AUTH ROUTES =====================

@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email sudah terdaftar")
    
    user_id = str(uuid.uuid4())
    user_doc = {
        "id": user_id,
        "email": user_data.email,
        "name": user_data.name,
        "role": user_data.role,
        "subject": user_data.subject,
        "password": hash_password(user_data.password),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(user_doc)
    
    token = create_token(user_id, user_data.role)
    user_response = UserResponse(
        id=user_id,
        email=user_data.email,
        name=user_data.name,
        role=user_data.role,
        subject=user_data.subject,
        created_at=user_doc["created_at"]
    )
    return TokenResponse(access_token=token, user=user_response)

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user or not verify_password(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="Email atau password salah")
    
    token = create_token(user["id"], user["role"])
    user_response = UserResponse(
        id=user["id"],
        email=user["email"],
        name=user["name"],
        role=user["role"],
        subject=user.get("subject"),
        created_at=user["created_at"]
    )
    return TokenResponse(access_token=token, user=user_response)

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    return UserResponse(
        id=current_user["id"],
        email=current_user["email"],
        name=current_user["name"],
        role=current_user["role"],
        subject=current_user.get("subject"),
        created_at=current_user["created_at"]
    )

# ===================== USER MANAGEMENT (ADMIN) =====================

@api_router.get("/admin/users", response_model=List[UserResponse])
async def get_all_users(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Akses ditolak")
    users = await db.users.find({}, {"_id": 0, "password": 0}).to_list(1000)
    return [UserResponse(**u) for u in users]

@api_router.delete("/admin/users/{user_id}")
async def delete_user(user_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Akses ditolak")
    result = await db.users.delete_one({"id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
    return {"message": "User berhasil dihapus"}

# ===================== SUBJECT ROUTES =====================

@api_router.get("/subjects", response_model=List[SubjectModel])
async def get_subjects():
    subjects = await db.subjects.find({}, {"_id": 0}).to_list(100)
    return subjects

@api_router.post("/subjects", response_model=SubjectModel)
async def create_subject(subject: SubjectModel, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Akses ditolak")
    await db.subjects.insert_one(subject.model_dump())
    return subject

# ===================== LEARNING MATERIAL ROUTES =====================

@api_router.get("/materials/{subject_id}", response_model=List[LearningMaterial])
async def get_materials(subject_id: str):
    materials = await db.learning_materials.find({"subject_id": subject_id}, {"_id": 0}).to_list(100)
    return materials

@api_router.post("/materials", response_model=LearningMaterial)
async def create_material(material: LearningMaterialCreate, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    material_doc = LearningMaterial(
        **material.model_dump(),
        created_by=current_user["id"]
    )
    await db.learning_materials.insert_one(material_doc.model_dump())
    return material_doc

@api_router.delete("/materials/{material_id}")
async def delete_material(material_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    result = await db.learning_materials.delete_one({"id": material_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Materi tidak ditemukan")
    return {"message": "Materi berhasil dihapus"}

# ===================== QUESTION ROUTES =====================

@api_router.get("/questions/{subject_id}", response_model=List[Question])
async def get_questions(subject_id: str, question_type: Optional[str] = None):
    query = {"subject_id": subject_id}
    if question_type:
        query["question_type"] = question_type
    questions = await db.questions.find(query, {"_id": 0}).to_list(500)
    return questions

@api_router.post("/questions", response_model=Question)
async def create_question(question: QuestionCreate, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    question_doc = Question(
        **question.model_dump(),
        created_by=current_user["id"]
    )
    await db.questions.insert_one(question_doc.model_dump())
    return question_doc

@api_router.delete("/questions/{question_id}")
async def delete_question(question_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    result = await db.questions.delete_one({"id": question_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Soal tidak ditemukan")
    return {"message": "Soal berhasil dihapus"}

# ===================== AI CHATBOT ROUTES =====================

@api_router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(message: ChatMessage, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Hanya siswa yang dapat mengakses chatbot")
    
    # Get subject info
    subject = await db.subjects.find_one({"id": message.subject_id}, {"_id": 0})
    subject_name = subject["name"] if subject else "Umum"
    
    # Get learning materials for context
    materials = await db.learning_materials.find(
        {"subject_id": message.subject_id},
        {"_id": 0, "content": 1, "title": 1, "topic": 1}
    ).to_list(10)
    
    context = "\n".join([f"- {m['title']}: {m['content'][:500]}" for m in materials])
    
    session_id = f"{current_user['id']}_{message.subject_id}"
    
    system_message = f"""Kamu adalah asisten pembelajaran AI yang ramah untuk siswa SMP kelas 7 di SMP Negeri 1 Balikpapan.
Mata pelajaran: {subject_name}
Topik: {message.topic or 'Umum'}

Materi referensi:
{context}

Panduan:
1. Gunakan bahasa Indonesia yang sederhana dan mudah dipahami
2. Berikan penjelasan dengan contoh konkret
3. Jika siswa bertanya, jawab dengan sabar dan detail
4. Berikan latihan singkat jika diperlukan
5. Motivasi siswa untuk terus belajar
6. Fokus pada literasi (pemahaman teks, diagram, logika) dan numerasi (perhitungan, data, grafik)"""

    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=session_id,
            system_message=system_message
        ).with_model("gemini", "gemini-3-flash-preview")
        
        user_message = UserMessage(text=message.message)
        response = await chat.send_message(user_message)
        
        # Update pre-assessment progress
        await db.pre_assessment.update_one(
            {"student_id": current_user["id"], "subject_id": message.subject_id},
            {
                "$inc": {"chat_interactions": 1},
                "$set": {"last_updated": datetime.now(timezone.utc).isoformat()}
            },
            upsert=True
        )
        
        # Save chat history
        await db.chat_history.insert_one({
            "id": str(uuid.uuid4()),
            "student_id": current_user["id"],
            "subject_id": message.subject_id,
            "user_message": message.message,
            "ai_response": response,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        return ChatResponse(response=response, session_id=session_id)
    except Exception as e:
        logger.error(f"AI Chat error: {e}")
        raise HTTPException(status_code=500, detail="Gagal berkomunikasi dengan AI")

@api_router.get("/chat/history/{subject_id}")
async def get_chat_history(subject_id: str, current_user: dict = Depends(get_current_user)):
    history = await db.chat_history.find(
        {"student_id": current_user["id"], "subject_id": subject_id},
        {"_id": 0}
    ).sort("timestamp", -1).to_list(50)
    return history

# ===================== PRE-ASSESSMENT ROUTES =====================

@api_router.get("/pre-assessment/{subject_id}", response_model=PreAssessmentProgress)
async def get_pre_assessment_progress(subject_id: str, current_user: dict = Depends(get_current_user)):
    progress = await db.pre_assessment.find_one(
        {"student_id": current_user["id"], "subject_id": subject_id},
        {"_id": 0}
    )
    if not progress:
        progress = PreAssessmentProgress(
            student_id=current_user["id"],
            subject_id=subject_id
        ).model_dump()
        await db.pre_assessment.insert_one(progress)
    
    # Calculate readiness
    chat_score = min(progress.get("chat_interactions", 0) / 5, 1) * 30
    practice_total = progress.get("practice_completed", 0)
    practice_correct = progress.get("practice_correct", 0)
    practice_score = (practice_correct / max(practice_total, 1)) * 70 if practice_total >= 3 else 0
    
    readiness = chat_score + practice_score
    is_ready = readiness >= 70 and progress.get("chat_interactions", 0) >= 3 and practice_total >= 3
    
    await db.pre_assessment.update_one(
        {"student_id": current_user["id"], "subject_id": subject_id},
        {"$set": {"readiness_score": readiness, "is_ready": is_ready}}
    )
    
    progress["readiness_score"] = readiness
    progress["is_ready"] = is_ready
    
    return PreAssessmentProgress(**progress)

@api_router.get("/practice/questions/{subject_id}")
async def get_practice_questions(subject_id: str, current_user: dict = Depends(get_current_user)):
    # Get adaptive questions based on student progress
    progress = await db.pre_assessment.find_one(
        {"student_id": current_user["id"], "subject_id": subject_id},
        {"_id": 0}
    )
    
    difficulty = "easy"
    if progress:
        score = progress.get("practice_correct", 0) / max(progress.get("practice_completed", 1), 1)
        if score > 0.7:
            difficulty = "hard"
        elif score > 0.4:
            difficulty = "medium"
    
    questions = await db.questions.find(
        {"subject_id": subject_id, "difficulty": difficulty},
        {"_id": 0, "correct_answer": 0, "explanation": 0}
    ).to_list(5)
    
    if len(questions) < 5:
        # Get more questions if not enough
        more = await db.questions.find(
            {"subject_id": subject_id},
            {"_id": 0, "correct_answer": 0, "explanation": 0}
        ).to_list(5 - len(questions))
        questions.extend(more)
    
    return questions

@api_router.post("/practice/submit")
async def submit_practice(submission: PracticeSubmission, current_user: dict = Depends(get_current_user)):
    question = await db.questions.find_one({"id": submission.question_id}, {"_id": 0})
    if not question:
        raise HTTPException(status_code=404, detail="Soal tidak ditemukan")
    
    is_correct = submission.answer == question["correct_answer"]
    
    # Update progress
    await db.pre_assessment.update_one(
        {"student_id": current_user["id"], "subject_id": question["subject_id"]},
        {
            "$inc": {
                "practice_completed": 1,
                "practice_correct": 1 if is_correct else 0
            },
            "$set": {"last_updated": datetime.now(timezone.utc).isoformat()}
        },
        upsert=True
    )
    
    return {
        "correct": is_correct,
        "correct_answer": question["correct_answer"],
        "explanation": question["explanation"]
    }

# ===================== ASSESSMENT ROUTES =====================

@api_router.post("/assessment/start")
async def start_assessment(subject_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Hanya siswa yang dapat mengakses asesmen")
    
    # Check eligibility
    progress = await db.pre_assessment.find_one(
        {"student_id": current_user["id"], "subject_id": subject_id},
        {"_id": 0}
    )
    
    if not progress or not progress.get("is_ready", False):
        raise HTTPException(
            status_code=403, 
            detail="Anda belum memenuhi syarat untuk asesmen. Selesaikan pra-asesmen terlebih dahulu."
        )
    
    # Create assessment session
    session = AssessmentSession(
        student_id=current_user["id"],
        subject_id=subject_id
    )
    await db.assessments.insert_one(session.model_dump())
    
    # Get assessment questions
    questions = await db.questions.find(
        {"subject_id": subject_id},
        {"_id": 0, "correct_answer": 0, "explanation": 0}
    ).to_list(20)
    
    return {
        "session_id": session.id,
        "questions": questions,
        "time_limit": 60  # minutes
    }

@api_router.post("/assessment/submit")
async def submit_assessment(
    session_id: str,
    answers: List[AssessmentAnswer],
    current_user: dict = Depends(get_current_user)
):
    session = await db.assessments.find_one({"id": session_id}, {"_id": 0})
    if not session or session["student_id"] != current_user["id"]:
        raise HTTPException(status_code=404, detail="Sesi asesmen tidak ditemukan")
    
    if session["status"] == "completed":
        raise HTTPException(status_code=400, detail="Asesmen sudah selesai")
    
    # Calculate score
    correct = 0
    literacy_correct = 0
    literacy_total = 0
    numeracy_correct = 0
    numeracy_total = 0
    
    for ans in answers:
        question = await db.questions.find_one({"id": ans.question_id}, {"_id": 0})
        if question:
            is_correct = ans.answer == question["correct_answer"]
            if is_correct:
                correct += 1
            
            if question["question_type"] == "literacy":
                literacy_total += 1
                if is_correct:
                    literacy_correct += 1
            else:
                numeracy_total += 1
                if is_correct:
                    numeracy_correct += 1
    
    total = len(answers)
    score = (correct / max(total, 1)) * 100
    literacy_score = (literacy_correct / max(literacy_total, 1)) * 100
    numeracy_score = (numeracy_correct / max(numeracy_total, 1)) * 100
    
    # Update session
    await db.assessments.update_one(
        {"id": session_id},
        {
            "$set": {
                "completed_at": datetime.now(timezone.utc).isoformat(),
                "answers": [a.model_dump() for a in answers],
                "score": score,
                "literacy_score": literacy_score,
                "numeracy_score": numeracy_score,
                "status": "completed"
            }
        }
    )
    
    # Generate classification and recommendation
    classification = "Low" if score < 50 else "Medium" if score < 75 else "High"
    recommendation = "Remedial" if score < 50 else "Reinforcement" if score < 75 else "Enrichment"
    
    # Save analysis
    analysis = {
        "id": str(uuid.uuid4()),
        "student_id": current_user["id"],
        "student_name": current_user["name"],
        "subject_id": session["subject_id"],
        "session_id": session_id,
        "classification": classification,
        "literacy_score": literacy_score,
        "numeracy_score": numeracy_score,
        "overall_score": score,
        "recommendation": recommendation,
        "tab_violations": session.get("tab_violations", 0),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.student_analysis.insert_one(analysis)
    
    return {
        "score": score,
        "literacy_score": literacy_score,
        "numeracy_score": numeracy_score,
        "classification": classification,
        "recommendation": recommendation,
        "correct": correct,
        "total": total
    }

@api_router.post("/assessment/tab-violation")
async def log_tab_violation(violation: TabViolation, current_user: dict = Depends(get_current_user)):
    session = await db.assessments.find_one({"id": violation.session_id}, {"_id": 0})
    if not session or session["student_id"] != current_user["id"]:
        raise HTTPException(status_code=404, detail="Sesi tidak ditemukan")
    
    # Increment violation count
    await db.assessments.update_one(
        {"id": violation.session_id},
        {"$inc": {"tab_violations": 1}}
    )
    
    # Log integrity issue
    log = IntegrityLog(
        student_id=current_user["id"],
        student_name=current_user["name"],
        session_id=violation.session_id,
        subject_id=session["subject_id"],
        violation_type="tab_switch",
        timestamp=violation.timestamp
    )
    await db.integrity_logs.insert_one(log.model_dump())
    
    return {"message": "Pelanggaran tercatat", "reset_required": True}

# ===================== STUDENT RESULTS =====================

@api_router.get("/student/results")
async def get_student_results(current_user: dict = Depends(get_current_user)):
    results = await db.assessments.find(
        {"student_id": current_user["id"], "status": "completed"},
        {"_id": 0}
    ).sort("completed_at", -1).to_list(50)
    return results

@api_router.get("/student/analysis")
async def get_student_analysis(current_user: dict = Depends(get_current_user)):
    analysis = await db.student_analysis.find(
        {"student_id": current_user["id"]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(50)
    return analysis

# ===================== TEACHER DASHBOARD =====================

@api_router.get("/teacher/students")
async def get_teacher_students(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    students = await db.users.find(
        {"role": "student"},
        {"_id": 0, "password": 0}
    ).to_list(500)
    
    # Get progress for each student
    for student in students:
        progress = await db.pre_assessment.find(
            {"student_id": student["id"]},
            {"_id": 0}
        ).to_list(10)
        student["pre_assessment"] = progress
        
        assessments = await db.assessments.find(
            {"student_id": student["id"], "status": "completed"},
            {"_id": 0}
        ).to_list(10)
        student["assessments"] = assessments
    
    return students

@api_router.get("/teacher/readiness/{subject_id}")
async def get_readiness_status(subject_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    progress_list = await db.pre_assessment.find(
        {"subject_id": subject_id},
        {"_id": 0}
    ).to_list(500)
    
    # Enrich with student names
    for progress in progress_list:
        student = await db.users.find_one(
            {"id": progress["student_id"]},
            {"_id": 0, "name": 1, "email": 1}
        )
        if student:
            progress["student_name"] = student["name"]
            progress["student_email"] = student["email"]
    
    return progress_list

@api_router.get("/teacher/integrity-logs")
async def get_integrity_logs(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    subject_filter = {}
    if current_user["role"] == "teacher" and current_user.get("subject"):
        # Get subject ID by name
        subject = await db.subjects.find_one({"name": current_user["subject"]}, {"_id": 0})
        if subject:
            subject_filter["subject_id"] = subject["id"]
    
    logs = await db.integrity_logs.find(subject_filter, {"_id": 0}).sort("timestamp", -1).to_list(200)
    return logs

@api_router.get("/teacher/analytics/{subject_id}")
async def get_analytics(subject_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    # Get all completed assessments for subject
    assessments = await db.assessments.find(
        {"subject_id": subject_id, "status": "completed"},
        {"_id": 0}
    ).to_list(1000)
    
    # Get all analysis
    analysis = await db.student_analysis.find(
        {"subject_id": subject_id},
        {"_id": 0}
    ).to_list(1000)
    
    # Calculate statistics
    total_students = len(set([a["student_id"] for a in assessments]))
    avg_score = sum([a.get("score", 0) for a in assessments]) / max(len(assessments), 1)
    avg_literacy = sum([a.get("literacy_score", 0) for a in analysis]) / max(len(analysis), 1)
    avg_numeracy = sum([a.get("numeracy_score", 0) for a in analysis]) / max(len(analysis), 1)
    
    # Classification distribution
    classifications = {"Low": 0, "Medium": 0, "High": 0}
    for a in analysis:
        classifications[a.get("classification", "Medium")] += 1
    
    # Recommendation distribution
    recommendations = {"Remedial": 0, "Reinforcement": 0, "Enrichment": 0}
    for a in analysis:
        recommendations[a.get("recommendation", "Reinforcement")] += 1
    
    # Integrity issues
    integrity_count = await db.integrity_logs.count_documents({"subject_id": subject_id})
    
    return {
        "total_students": total_students,
        "total_assessments": len(assessments),
        "average_score": round(avg_score, 2),
        "average_literacy": round(avg_literacy, 2),
        "average_numeracy": round(avg_numeracy, 2),
        "classifications": classifications,
        "recommendations": recommendations,
        "integrity_issues": integrity_count,
        "recent_assessments": assessments[:10]
    }

@api_router.get("/teacher/student-analysis")
async def get_all_student_analysis(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    analysis = await db.student_analysis.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    return analysis

# ===================== ADMIN DASHBOARD =====================

@api_router.get("/admin/stats")
async def get_admin_stats(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    total_students = await db.users.count_documents({"role": "student"})
    total_teachers = await db.users.count_documents({"role": "teacher"})
    total_admins = await db.users.count_documents({"role": "admin"})
    total_subjects = await db.subjects.count_documents({})
    total_questions = await db.questions.count_documents({})
    total_materials = await db.learning_materials.count_documents({})
    total_assessments = await db.assessments.count_documents({"status": "completed"})
    total_integrity_issues = await db.integrity_logs.count_documents({})
    
    return {
        "users": {
            "students": total_students,
            "teachers": total_teachers,
            "admins": total_admins,
            "total": total_students + total_teachers + total_admins
        },
        "content": {
            "subjects": total_subjects,
            "questions": total_questions,
            "materials": total_materials
        },
        "activity": {
            "assessments": total_assessments,
            "integrity_issues": total_integrity_issues
        }
    }

# ===================== SEED DATA =====================

@api_router.post("/seed")
async def seed_database():
    """Seed database with initial data for demo"""
    
    # Check if already seeded
    existing = await db.subjects.find_one({})
    if existing:
        return {"message": "Database sudah memiliki data"}
    
    # Create subjects
    subjects = [
        SubjectModel(
            id="subject-ipa",
            name="IPA SMP",
            code="IPA",
            description="Ilmu Pengetahuan Alam untuk SMP Kelas 7"
        ),
        SubjectModel(
            id="subject-informatika",
            name="Informatika",
            code="INF",
            description="Informatika Fase D Kurikulum Merdeka"
        )
    ]
    
    for subject in subjects:
        await db.subjects.insert_one(subject.model_dump())
    
    # Create sample questions - IPA Literacy
    ipa_literacy_questions = [
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-ipa",
            topic="Ekosistem",
            question_text="Berdasarkan teks berikut: 'Dalam ekosistem hutan, tumbuhan hijau menghasilkan makanan melalui fotosintesis. Hewan herbivora memakan tumbuhan, dan hewan karnivora memakan herbivora.' Manakah pernyataan yang BENAR?",
            options=[
                "Karnivora adalah produsen dalam ekosistem",
                "Tumbuhan hijau disebut konsumen primer",
                "Herbivora memakan karnivora",
                "Tumbuhan hijau adalah produsen dalam rantai makanan"
            ],
            correct_answer=3,
            explanation="Tumbuhan hijau yang melakukan fotosintesis disebut produsen karena menghasilkan makanan sendiri.",
            difficulty="easy",
            question_type="literacy",
            created_by="system"
        ),
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-ipa",
            topic="Sistem Pencernaan",
            question_text="Perhatikan diagram sistem pencernaan manusia. Organ X ditunjukkan sebagai kantong yang menyimpan empedu. Organ X adalah...",
            options=[
                "Lambung",
                "Pankreas",
                "Kantung empedu",
                "Usus besar"
            ],
            correct_answer=2,
            explanation="Kantung empedu adalah organ yang menyimpan empedu yang diproduksi oleh hati untuk membantu pencernaan lemak.",
            difficulty="medium",
            question_type="literacy",
            created_by="system"
        ),
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-ipa",
            topic="Klasifikasi Makhluk Hidup",
            question_text="Dari teks: 'Kucing dan harimau memiliki ciri-ciri tubuh yang mirip seperti cakar yang dapat ditarik, mata yang dapat melihat dalam gelap, dan gigi taring yang tajam.' Kesimpulan yang tepat adalah...",
            options=[
                "Kucing dan harimau tidak memiliki hubungan kekerabatan",
                "Kucing dan harimau termasuk dalam famili yang sama",
                "Harimau adalah nenek moyang kucing",
                "Kucing lebih besar dari harimau"
            ],
            correct_answer=1,
            explanation="Kesamaan ciri morfologi menunjukkan bahwa kucing dan harimau termasuk dalam famili Felidae.",
            difficulty="medium",
            question_type="literacy",
            created_by="system"
        )
    ]
    
    # Create sample questions - IPA Numeracy
    ipa_numeracy_questions = [
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-ipa",
            topic="Pengukuran",
            question_text="Sebuah benda memiliki massa 2,5 kg dan volume 500 cm³. Berapakah massa jenis benda tersebut?",
            options=[
                "0,005 g/cm³",
                "5 g/cm³",
                "0,5 g/cm³",
                "50 g/cm³"
            ],
            correct_answer=1,
            explanation="Massa jenis = massa/volume = 2500 g / 500 cm³ = 5 g/cm³",
            difficulty="medium",
            question_type="numeracy",
            created_by="system"
        ),
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-ipa",
            topic="Suhu dan Kalor",
            question_text="Grafik menunjukkan perubahan suhu air dari 0°C menjadi 100°C dalam 10 menit dengan pemanasan konstan. Berapa laju kenaikan suhu per menit?",
            options=[
                "5°C/menit",
                "10°C/menit",
                "15°C/menit",
                "20°C/menit"
            ],
            correct_answer=1,
            explanation="Laju = (100-0)/10 = 10°C/menit",
            difficulty="easy",
            question_type="numeracy",
            created_by="system"
        )
    ]
    
    # Create sample questions - Informatika
    inf_literacy_questions = [
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-informatika",
            topic="Computational Thinking",
            question_text="Dalam memecahkan masalah, langkah pertama dalam berpikir komputasional adalah...",
            options=[
                "Menulis kode program",
                "Dekomposisi - memecah masalah menjadi bagian lebih kecil",
                "Menjalankan program",
                "Membeli komputer baru"
            ],
            correct_answer=1,
            explanation="Dekomposisi adalah langkah pertama dalam computational thinking untuk memecah masalah besar menjadi sub-masalah yang lebih mudah diselesaikan.",
            difficulty="easy",
            question_type="literacy",
            created_by="system"
        ),
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-informatika",
            topic="Digital Citizenship",
            question_text="Manakah yang merupakan contoh perilaku digital yang baik (digital citizenship)?",
            options=[
                "Membagikan password kepada teman",
                "Menyebarkan berita tanpa verifikasi",
                "Menghormati hak cipta dan privasi orang lain",
                "Mengunduh software bajakan"
            ],
            correct_answer=2,
            explanation="Digital citizenship yang baik mencakup menghormati hak cipta, privasi, dan etika dalam penggunaan teknologi digital.",
            difficulty="easy",
            question_type="literacy",
            created_by="system"
        ),
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-informatika",
            topic="Algoritma",
            question_text="Perhatikan algoritma berikut:\n1. Mulai\n2. Input nilai A dan B\n3. Jika A > B, cetak A\n4. Jika tidak, cetak B\n5. Selesai\n\nAlgoritma ini digunakan untuk...",
            options=[
                "Menjumlahkan dua bilangan",
                "Mencari nilai terkecil",
                "Mencari nilai terbesar",
                "Mengurangi dua bilangan"
            ],
            correct_answer=2,
            explanation="Algoritma ini membandingkan dua nilai dan mencetak nilai yang lebih besar.",
            difficulty="medium",
            question_type="literacy",
            created_by="system"
        )
    ]
    
    # Informatika Numeracy
    inf_numeracy_questions = [
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-informatika",
            topic="Data Analysis",
            question_text="Dari data nilai siswa: 75, 80, 85, 90, 70. Berapakah rata-rata nilai tersebut?",
            options=[
                "75",
                "80",
                "85",
                "90"
            ],
            correct_answer=1,
            explanation="Rata-rata = (75+80+85+90+70)/5 = 400/5 = 80",
            difficulty="easy",
            question_type="numeracy",
            created_by="system"
        ),
        Question(
            id=str(uuid.uuid4()),
            subject_id="subject-informatika",
            topic="Sistem Digital",
            question_text="Konversi bilangan biner 1010 ke desimal adalah...",
            options=[
                "8",
                "10",
                "12",
                "14"
            ],
            correct_answer=1,
            explanation="1010 biner = 1×8 + 0×4 + 1×2 + 0×1 = 8 + 0 + 2 + 0 = 10 desimal",
            difficulty="medium",
            question_type="numeracy",
            created_by="system"
        )
    ]
    
    # Insert all questions
    all_questions = ipa_literacy_questions + ipa_numeracy_questions + inf_literacy_questions + inf_numeracy_questions
    for q in all_questions:
        await db.questions.insert_one(q.model_dump())
    
    # Create sample learning materials
    materials = [
        LearningMaterial(
            id=str(uuid.uuid4()),
            subject_id="subject-ipa",
            title="Pengenalan Ekosistem",
            content="Ekosistem adalah suatu sistem ekologi yang terbentuk oleh hubungan timbal balik antara makhluk hidup dengan lingkungannya. Komponen ekosistem terdiri dari komponen biotik (makhluk hidup) dan abiotik (tak hidup). Dalam ekosistem terjadi aliran energi dan siklus materi.",
            topic="Ekosistem",
            material_type="literacy",
            created_by="system"
        ),
        LearningMaterial(
            id=str(uuid.uuid4()),
            subject_id="subject-informatika",
            title="Dasar Berpikir Komputasional",
            content="Berpikir komputasional adalah cara berpikir untuk menyelesaikan masalah dengan cara yang dapat diimplementasikan oleh komputer. Ada 4 pilar utama: Dekomposisi (memecah masalah), Pengenalan Pola, Abstraksi (fokus pada hal penting), dan Algoritma (langkah-langkah penyelesaian).",
            topic="Computational Thinking",
            material_type="literacy",
            created_by="system"
        )
    ]
    
    for m in materials:
        await db.learning_materials.insert_one(m.model_dump())
    
    # Create demo users
    demo_users = [
        {
            "id": "admin-1",
            "email": "admin@smpn1balikpapan.sch.id",
            "name": "Administrator",
            "role": "admin",
            "subject": None,
            "password": hash_password("admin123"),
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "teacher-ipa",
            "email": "guru.ipa@smpn1balikpapan.sch.id",
            "name": "Budi Santoso",
            "role": "teacher",
            "subject": "IPA SMP",
            "password": hash_password("guru123"),
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "teacher-inf",
            "email": "guru.informatika@smpn1balikpapan.sch.id",
            "name": "Siti Rahayu",
            "role": "teacher",
            "subject": "Informatika",
            "password": hash_password("guru123"),
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "student-1",
            "email": "siswa1@smpn1balikpapan.sch.id",
            "name": "Ahmad Fauzi",
            "role": "student",
            "subject": None,
            "password": hash_password("siswa123"),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    for user in demo_users:
        existing = await db.users.find_one({"email": user["email"]})
        if not existing:
            await db.users.insert_one(user)
    
    return {
        "message": "Database berhasil di-seed",
        "data": {
            "subjects": len(subjects),
            "questions": len(all_questions),
            "materials": len(materials),
            "users": len(demo_users)
        }
    }

# ===================== ROOT ROUTES =====================

@api_router.get("/")
async def root():
    return {"message": "LitNum AI - Sistem Pembelajaran Penguatan Literasi dan Numerasi Berbasis AI"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
