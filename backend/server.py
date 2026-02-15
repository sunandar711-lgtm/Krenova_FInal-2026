from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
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
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import io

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

# ===================== BADGE DEFINITIONS =====================
BADGES = {
    "first_chat": {"name": "Penanya Pemula", "description": "Bertanya pertama kali ke AI", "xp": 10, "icon": "💬"},
    "chat_master": {"name": "Master Bertanya", "description": "Bertanya 10 kali ke AI", "xp": 50, "icon": "🎯"},
    "first_practice": {"name": "Latihan Pertama", "description": "Menyelesaikan latihan pertama", "xp": 15, "icon": "📝"},
    "practice_warrior": {"name": "Pejuang Latihan", "description": "Menyelesaikan 10 latihan", "xp": 75, "icon": "⚔️"},
    "perfect_score": {"name": "Nilai Sempurna", "description": "Mendapat nilai 100 di latihan", "xp": 100, "icon": "🌟"},
    "assessment_complete": {"name": "Penyelesai Asesmen", "description": "Menyelesaikan asesmen pertama", "xp": 50, "icon": "🏆"},
    "high_achiever": {"name": "Berprestasi Tinggi", "description": "Mendapat klasifikasi Tinggi", "xp": 150, "icon": "👑"},
    "literacy_expert": {"name": "Ahli Literasi", "description": "Skor literasi di atas 80%", "xp": 100, "icon": "📚"},
    "numeracy_expert": {"name": "Ahli Numerasi", "description": "Skor numerasi di atas 80%", "xp": 100, "icon": "🔢"},
    "consistent_learner": {"name": "Pembelajar Konsisten", "description": "Belajar 5 hari berturut-turut", "xp": 200, "icon": "🔥"},
    "subject_master_ipa": {"name": "Master IPA", "description": "Menguasai semua topik IPA", "xp": 300, "icon": "🔬"},
    "subject_master_inf": {"name": "Master Informatika", "description": "Menguasai semua topik Informatika", "xp": 300, "icon": "💻"},
}

# ===================== MODELS =====================

class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: str = Field(..., pattern="^(student|teacher|admin|parent)$")

class UserCreate(UserBase):
    password: str
    subject: Optional[str] = None
    child_id: Optional[str] = None  # For parents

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
    child_id: Optional[str] = None
    xp: int = 0
    level: int = 1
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
    material_type: str = "literacy"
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
    stimulus: Optional[str] = None  # ANBK stimulus text/table/infographic
    stimulus_id: Optional[str] = None  # Group questions by stimulus
    question_text: str
    options: List[str]
    correct_answer: int
    explanation: str
    difficulty: str = "medium"
    question_type: str = "literacy"  # literacy or numeracy
    cognitive_level: str = "menemukan_informasi"  # menemukan_informasi, interpretasi, evaluasi
    created_by: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class QuestionCreate(BaseModel):
    subject_id: str
    topic: str
    stimulus: Optional[str] = None
    stimulus_id: Optional[str] = None
    question_text: str
    options: List[str]
    correct_answer: int
    explanation: str
    difficulty: str = "medium"
    question_type: str = "literacy"
    cognitive_level: str = "menemukan_informasi"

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

class Badge(BaseModel):
    badge_id: str
    name: str
    description: str
    icon: str
    xp: int
    earned_at: str

class ParentLinkRequest(BaseModel):
    child_email: str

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

def calculate_level(xp: int) -> int:
    """Calculate level based on XP (100 XP per level)"""
    return max(1, (xp // 100) + 1)

async def award_badge(student_id: str, badge_id: str):
    """Award a badge to student if not already earned"""
    if badge_id not in BADGES:
        return None
    
    existing = await db.badges.find_one({"student_id": student_id, "badge_id": badge_id})
    if existing:
        return None
    
    badge_info = BADGES[badge_id]
    badge = {
        "id": str(uuid.uuid4()),
        "student_id": student_id,
        "badge_id": badge_id,
        "name": badge_info["name"],
        "description": badge_info["description"],
        "icon": badge_info["icon"],
        "xp": badge_info["xp"],
        "earned_at": datetime.now(timezone.utc).isoformat()
    }
    await db.badges.insert_one(badge)
    
    # Add XP to user
    await db.users.update_one(
        {"id": student_id},
        {"$inc": {"xp": badge_info["xp"]}}
    )
    
    return badge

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
        "child_id": user_data.child_id,
        "password": hash_password(user_data.password),
        "xp": 0,
        "level": 1,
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
        child_id=user_data.child_id,
        xp=0,
        level=1,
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
        child_id=user.get("child_id"),
        xp=user.get("xp", 0),
        level=calculate_level(user.get("xp", 0)),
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
        child_id=current_user.get("child_id"),
        xp=current_user.get("xp", 0),
        level=calculate_level(current_user.get("xp", 0)),
        created_at=current_user["created_at"]
    )

# ===================== USER MANAGEMENT (ADMIN) =====================

@api_router.get("/admin/users", response_model=List[UserResponse])
async def get_all_users(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Akses ditolak")
    users = await db.users.find({}, {"_id": 0, "password": 0}).to_list(1000)
    return [UserResponse(
        id=u["id"],
        email=u["email"],
        name=u["name"],
        role=u["role"],
        subject=u.get("subject"),
        child_id=u.get("child_id"),
        xp=u.get("xp", 0),
        level=calculate_level(u.get("xp", 0)),
        created_at=u["created_at"]
    ) for u in users]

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
    
    # Updated system message with learning-only restriction
    system_message = f"""Kamu adalah asisten pembelajaran AI yang ramah untuk siswa SMP kelas 7 di SMP Negeri 1 Balikpapan.
Nama kamu adalah "Asisten LitNum AI" yang ditugaskan oleh Pak Nandar.

Mata pelajaran: {subject_name}
Topik: {message.topic or 'Umum'}

Materi referensi:
{context}

ATURAN PENTING:
1. Kamu HANYA boleh menjawab pertanyaan yang berkaitan dengan PEMBELAJARAN, khususnya:
   - Mata pelajaran IPA SMP (ekosistem, sistem organ, klasifikasi makhluk hidup, pengukuran, suhu, kalor, dll)
   - Mata pelajaran Informatika (computational thinking, algoritma, data analysis, sistem digital, digital citizenship)
   - Literasi (pemahaman teks, diagram, logika)
   - Numerasi (perhitungan, data, grafik)

2. Jika siswa bertanya tentang hal yang TIDAK BERKAITAN dengan pembelajaran (seperti gosip, game, hiburan, hal pribadi, dll), 
   WAJIB balas dengan: "Maaf, Saya hanya ditugaskan Pak Nandar untuk menjawab pertanyaan terkait dengan Pembelajaran. Silahkan tanyakan ulang sesuai Pembelajaran yah 😊"

3. Panduan menjawab pertanyaan pembelajaran:
   - Gunakan bahasa Indonesia yang sederhana dan mudah dipahami
   - Berikan penjelasan dengan contoh konkret
   - Jawab dengan sabar dan detail
   - Berikan latihan singkat jika diperlukan
   - Motivasi siswa untuk terus belajar
   - Fokus pada literasi dan numerasi"""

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
        
        # Award badges
        progress = await db.pre_assessment.find_one(
            {"student_id": current_user["id"], "subject_id": message.subject_id},
            {"_id": 0}
        )
        
        if progress:
            if progress.get("chat_interactions", 0) == 1:
                await award_badge(current_user["id"], "first_chat")
            elif progress.get("chat_interactions", 0) >= 10:
                await award_badge(current_user["id"], "chat_master")
        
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
    
    # Get questions with stimulus included
    questions = await db.questions.find(
        {"subject_id": subject_id, "difficulty": difficulty},
        {"_id": 0, "correct_answer": 0, "explanation": 0}
    ).to_list(5)
    
    if len(questions) < 5:
        more = await db.questions.find(
            {"subject_id": subject_id},
            {"_id": 0, "correct_answer": 0, "explanation": 0}
        ).to_list(5 - len(questions))
        questions.extend(more)
    
    # Group questions by stimulus_id for ANBK format
    stimulus_groups = {}
    for q in questions:
        stim_id = q.get("stimulus_id", "no_stimulus")
        if stim_id not in stimulus_groups:
            stimulus_groups[stim_id] = {
                "stimulus_id": stim_id,
                "stimulus": q.get("stimulus", ""),
                "stimulus_type": q.get("stimulus_type", "text"),
                "questions": []
            }
        stimulus_groups[stim_id]["questions"].append(q)
    
    return {
        "questions": questions,  # Flat list for backward compatibility
        "stimulus_groups": list(stimulus_groups.values()),  # Grouped by stimulus for ANBK display
        "format": "anbk"
    }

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
    
    # Award badges
    progress = await db.pre_assessment.find_one(
        {"student_id": current_user["id"], "subject_id": question["subject_id"]},
        {"_id": 0}
    )
    
    if progress:
        if progress.get("practice_completed", 0) == 1:
            await award_badge(current_user["id"], "first_practice")
        elif progress.get("practice_completed", 0) >= 10:
            await award_badge(current_user["id"], "practice_warrior")
        
        if is_correct and progress.get("practice_correct", 0) == progress.get("practice_completed", 0):
            # Perfect streak
            if progress.get("practice_completed", 0) >= 5:
                await award_badge(current_user["id"], "perfect_score")
    
    # Add XP for practice
    xp_gained = 10 if is_correct else 2
    await db.users.update_one(
        {"id": current_user["id"]},
        {"$inc": {"xp": xp_gained}}
    )
    
    return {
        "correct": is_correct,
        "correct_answer": question["correct_answer"],
        "explanation": question["explanation"],
        "xp_gained": xp_gained
    }

# ===================== ASSESSMENT ROUTES =====================

@api_router.post("/assessment/start")
async def start_assessment(subject_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Hanya siswa yang dapat mengakses asesmen")
    
    progress = await db.pre_assessment.find_one(
        {"student_id": current_user["id"], "subject_id": subject_id},
        {"_id": 0}
    )
    
    if not progress or not progress.get("is_ready", False):
        raise HTTPException(
            status_code=403, 
            detail="Anda belum memenuhi syarat untuk asesmen. Selesaikan pra-asesmen terlebih dahulu."
        )
    
    session = AssessmentSession(
        student_id=current_user["id"],
        subject_id=subject_id
    )
    await db.assessments.insert_one(session.model_dump())
    
    # Get all questions with stimulus
    questions = await db.questions.find(
        {"subject_id": subject_id},
        {"_id": 0, "correct_answer": 0, "explanation": 0}
    ).to_list(20)
    
    # Group questions by stimulus_id for ANBK format
    stimulus_groups = {}
    for q in questions:
        stim_id = q.get("stimulus_id", "no_stimulus")
        if stim_id not in stimulus_groups:
            stimulus_groups[stim_id] = {
                "stimulus_id": stim_id,
                "stimulus": q.get("stimulus", ""),
                "stimulus_type": q.get("stimulus_type", "text"),
                "questions": []
            }
        stimulus_groups[stim_id]["questions"].append(q)
    
    return {
        "session_id": session.id,
        "questions": questions,  # Flat list for backward compatibility
        "stimulus_groups": list(stimulus_groups.values()),  # Grouped by stimulus for ANBK display
        "time_limit": 60,
        "format": "anbk"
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
    
    classification = "Low" if score < 50 else "Medium" if score < 75 else "High"
    recommendation = "Remedial" if score < 50 else "Reinforcement" if score < 75 else "Enrichment"
    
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
    
    # Award badges
    await award_badge(current_user["id"], "assessment_complete")
    
    if classification == "High":
        await award_badge(current_user["id"], "high_achiever")
    
    if literacy_score >= 80:
        await award_badge(current_user["id"], "literacy_expert")
    
    if numeracy_score >= 80:
        await award_badge(current_user["id"], "numeracy_expert")
    
    # Add XP based on score
    xp_gained = int(score * 2)  # Up to 200 XP for perfect score
    await db.users.update_one(
        {"id": current_user["id"]},
        {"$inc": {"xp": xp_gained}}
    )
    
    return {
        "score": score,
        "literacy_score": literacy_score,
        "numeracy_score": numeracy_score,
        "classification": classification,
        "recommendation": recommendation,
        "correct": correct,
        "total": total,
        "xp_gained": xp_gained
    }

@api_router.post("/assessment/tab-violation")
async def log_tab_violation(violation: TabViolation, current_user: dict = Depends(get_current_user)):
    session = await db.assessments.find_one({"id": violation.session_id}, {"_id": 0})
    if not session or session["student_id"] != current_user["id"]:
        raise HTTPException(status_code=404, detail="Sesi tidak ditemukan")
    
    await db.assessments.update_one(
        {"id": violation.session_id},
        {"$inc": {"tab_violations": 1}}
    )
    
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

# ===================== GAMIFICATION ROUTES =====================

@api_router.get("/gamification/badges")
async def get_student_badges(current_user: dict = Depends(get_current_user)):
    badges = await db.badges.find(
        {"student_id": current_user["id"]},
        {"_id": 0}
    ).sort("earned_at", -1).to_list(100)
    return badges

@api_router.get("/gamification/all-badges")
async def get_all_badges():
    """Get all available badges with their requirements"""
    return [
        {"badge_id": k, **v} for k, v in BADGES.items()
    ]

@api_router.get("/gamification/leaderboard")
async def get_leaderboard(limit: int = 20):
    """Get top students by XP"""
    students = await db.users.find(
        {"role": "student"},
        {"_id": 0, "password": 0}
    ).sort("xp", -1).limit(limit).to_list(limit)
    
    leaderboard = []
    for idx, student in enumerate(students):
        leaderboard.append({
            "rank": idx + 1,
            "student_id": student["id"],
            "name": student["name"],
            "xp": student.get("xp", 0),
            "level": calculate_level(student.get("xp", 0))
        })
    
    return leaderboard

@api_router.get("/gamification/stats")
async def get_gamification_stats(current_user: dict = Depends(get_current_user)):
    """Get student's gamification statistics"""
    xp = current_user.get("xp", 0)
    level = calculate_level(xp)
    xp_for_next_level = level * 100
    xp_progress = xp % 100
    
    badges = await db.badges.find({"student_id": current_user["id"]}, {"_id": 0}).to_list(100)
    
    # Get rank
    higher_count = await db.users.count_documents({
        "role": "student",
        "xp": {"$gt": xp}
    })
    rank = higher_count + 1
    
    return {
        "xp": xp,
        "level": level,
        "xp_for_next_level": xp_for_next_level,
        "xp_progress": xp_progress,
        "badges_count": len(badges),
        "total_badges": len(BADGES),
        "rank": rank
    }

# ===================== STUDENT RESULTS & PDF =====================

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

@api_router.get("/student/report/{session_id}")
async def generate_pdf_report(session_id: str, current_user: dict = Depends(get_current_user)):
    """Generate PDF report for a specific assessment session"""
    # Get assessment data
    assessment = await db.assessments.find_one({"id": session_id}, {"_id": 0})
    if not assessment:
        raise HTTPException(status_code=404, detail="Asesmen tidak ditemukan")
    
    # Check authorization
    if current_user["role"] == "student" and assessment["student_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    if current_user["role"] == "parent" and assessment["student_id"] != current_user.get("child_id"):
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    # Get analysis
    analysis = await db.student_analysis.find_one({"session_id": session_id}, {"_id": 0})
    
    # Get student info
    student = await db.users.find_one({"id": assessment["student_id"]}, {"_id": 0, "password": 0})
    
    # Get subject info
    subject = await db.subjects.find_one({"id": assessment["subject_id"]}, {"_id": 0})
    
    # Get badges
    badges = await db.badges.find({"student_id": assessment["student_id"]}, {"_id": 0}).to_list(100)
    
    # Create PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*cm, bottomMargin=1*cm)
    
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Title_Custom', fontSize=18, alignment=TA_CENTER, spaceAfter=20, fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='Subtitle', fontSize=12, alignment=TA_CENTER, spaceAfter=10, textColor=colors.grey))
    styles.add(ParagraphStyle(name='Header', fontSize=14, spaceAfter=10, fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='Normal_Custom', fontSize=10, spaceAfter=5))
    styles.add(ParagraphStyle(name='Footer_Custom', fontSize=8, alignment=TA_CENTER, textColor=colors.grey))
    
    elements = []
    
    # Header
    elements.append(Paragraph("LAPORAN HASIL ASESMEN", styles['Title_Custom']))
    elements.append(Paragraph("Sistem Pembelajaran Penguatan Literasi dan Numerasi Berbasis AI", styles['Subtitle']))
    elements.append(Paragraph("SMP Negeri 1 Balikpapan", styles['Subtitle']))
    elements.append(Spacer(1, 20))
    
    # Student Info
    elements.append(Paragraph("INFORMASI SISWA", styles['Header']))
    student_data = [
        ["Nama", ":", student["name"] if student else "N/A"],
        ["Email", ":", student["email"] if student else "N/A"],
        ["Mata Pelajaran", ":", subject["name"] if subject else "N/A"],
        ["Tanggal Asesmen", ":", assessment.get("completed_at", "N/A")[:10] if assessment.get("completed_at") else "N/A"],
    ]
    student_table = Table(student_data, colWidths=[3*cm, 0.5*cm, 10*cm])
    student_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(student_table)
    elements.append(Spacer(1, 20))
    
    # Score Summary
    elements.append(Paragraph("HASIL ASESMEN", styles['Header']))
    
    score = assessment.get("score", 0)
    literacy = assessment.get("literacy_score", analysis.get("literacy_score", 0) if analysis else 0)
    numeracy = assessment.get("numeracy_score", analysis.get("numeracy_score", 0) if analysis else 0)
    classification = analysis.get("classification", "N/A") if analysis else "N/A"
    recommendation = analysis.get("recommendation", "N/A") if analysis else "N/A"
    
    score_data = [
        ["Komponen", "Nilai", "Status"],
        ["Skor Total", f"{score:.1f}%", "✓" if score >= 70 else "✗"],
        ["Literasi", f"{literacy:.1f}%", "✓" if literacy >= 70 else "✗"],
        ["Numerasi", f"{numeracy:.1f}%", "✓" if numeracy >= 70 else "✗"],
    ]
    
    score_table = Table(score_data, colWidths=[6*cm, 4*cm, 3*cm])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4F46E5')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(score_table)
    elements.append(Spacer(1, 20))
    
    # Classification
    elements.append(Paragraph("KLASIFIKASI & REKOMENDASI", styles['Header']))
    
    class_color = colors.HexColor('#10B981') if classification == "High" else colors.HexColor('#F59E0B') if classification == "Medium" else colors.HexColor('#EF4444')
    class_text = "TINGGI" if classification == "High" else "SEDANG" if classification == "Medium" else "RENDAH"
    
    rec_text = "Pengayaan - Lanjutkan dengan materi lebih menantang" if recommendation == "Enrichment" else \
               "Penguatan - Perkuat pemahaman konsep dasar" if recommendation == "Reinforcement" else \
               "Remedial - Pelajari ulang materi yang belum dipahami"
    
    class_data = [
        ["Klasifikasi", class_text],
        ["Rekomendasi", rec_text],
    ]
    class_table = Table(class_data, colWidths=[4*cm, 10*cm])
    class_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (1, 0), (1, 0), class_color),
        ('TEXTCOLOR', (1, 0), (1, 0), colors.white),
        ('ALIGN', (1, 0), (1, 0), 'CENTER'),
    ]))
    elements.append(class_table)
    elements.append(Spacer(1, 20))
    
    # Gamification Stats
    if student:
        elements.append(Paragraph("PENCAPAIAN GAMIFIKASI", styles['Header']))
        xp = student.get("xp", 0)
        level = calculate_level(xp)
        
        game_data = [
            ["Level", str(level)],
            ["Total XP", str(xp)],
            ["Badge Diraih", f"{len(badges)}/{len(BADGES)}"],
        ]
        game_table = Table(game_data, colWidths=[4*cm, 10*cm])
        game_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(game_table)
        
        if badges:
            elements.append(Spacer(1, 10))
            elements.append(Paragraph("Badge yang Diraih:", styles['Normal_Custom']))
            badge_text = ", ".join([f"{b['icon']} {b['name']}" for b in badges[:5]])
            if len(badges) > 5:
                badge_text += f" (+{len(badges)-5} lainnya)"
            elements.append(Paragraph(badge_text, styles['Normal_Custom']))
    
    elements.append(Spacer(1, 30))
    
    # Footer
    elements.append(Paragraph(f"Dicetak pada: {datetime.now(timezone.utc).strftime('%d %B %Y %H:%M')} UTC", styles['Footer_Custom']))
    elements.append(Paragraph("Design By Sunandar Ero, S.Kom", styles['Footer_Custom']))
    
    doc.build(elements)
    buffer.seek(0)
    
    filename = f"Laporan_Asesmen_{student['name'].replace(' ', '_')}_{assessment.get('completed_at', 'N/A')[:10]}.pdf"
    
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

# ===================== PARENT PORTAL =====================

@api_router.post("/parent/link-child")
async def link_parent_to_child(request: ParentLinkRequest, current_user: dict = Depends(get_current_user)):
    """Link parent account to child's account"""
    if current_user["role"] != "parent":
        raise HTTPException(status_code=403, detail="Hanya akun orang tua yang dapat menghubungkan anak")
    
    child = await db.users.find_one({"email": request.child_email, "role": "student"}, {"_id": 0})
    if not child:
        raise HTTPException(status_code=404, detail="Siswa dengan email tersebut tidak ditemukan")
    
    await db.users.update_one(
        {"id": current_user["id"]},
        {"$set": {"child_id": child["id"]}}
    )
    
    return {"message": "Berhasil menghubungkan dengan akun anak", "child_name": child["name"]}

@api_router.get("/parent/child-progress")
async def get_child_progress(current_user: dict = Depends(get_current_user)):
    """Get child's learning progress (parent read-only view)"""
    if current_user["role"] != "parent":
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    child_id = current_user.get("child_id")
    if not child_id:
        raise HTTPException(status_code=400, detail="Belum ada anak yang terhubung")
    
    # Get child info
    child = await db.users.find_one({"id": child_id}, {"_id": 0, "password": 0})
    if not child:
        raise HTTPException(status_code=404, detail="Data anak tidak ditemukan")
    
    # Get pre-assessment progress
    pre_assessments = await db.pre_assessment.find(
        {"student_id": child_id},
        {"_id": 0}
    ).to_list(10)
    
    # Get completed assessments
    assessments = await db.assessments.find(
        {"student_id": child_id, "status": "completed"},
        {"_id": 0}
    ).sort("completed_at", -1).to_list(20)
    
    # Get analysis
    analysis = await db.student_analysis.find(
        {"student_id": child_id},
        {"_id": 0}
    ).sort("created_at", -1).to_list(20)
    
    # Get badges
    badges = await db.badges.find(
        {"student_id": child_id},
        {"_id": 0}
    ).to_list(100)
    
    # Get subjects
    subjects = await db.subjects.find({}, {"_id": 0}).to_list(10)
    
    return {
        "child": {
            "id": child["id"],
            "name": child["name"],
            "email": child["email"],
            "xp": child.get("xp", 0),
            "level": calculate_level(child.get("xp", 0))
        },
        "pre_assessments": pre_assessments,
        "assessments": assessments,
        "analysis": analysis,
        "badges": badges,
        "subjects": subjects
    }

# ===================== TEACHER DASHBOARD =====================

@api_router.get("/teacher/students")
async def get_teacher_students(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    students = await db.users.find(
        {"role": "student"},
        {"_id": 0, "password": 0}
    ).to_list(500)
    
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
        student["level"] = calculate_level(student.get("xp", 0))
    
    return students

@api_router.get("/teacher/readiness/{subject_id}")
async def get_readiness_status(subject_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    progress_list = await db.pre_assessment.find(
        {"subject_id": subject_id},
        {"_id": 0}
    ).to_list(500)
    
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
        subject = await db.subjects.find_one({"name": current_user["subject"]}, {"_id": 0})
        if subject:
            subject_filter["subject_id"] = subject["id"]
    
    logs = await db.integrity_logs.find(subject_filter, {"_id": 0}).sort("timestamp", -1).to_list(200)
    return logs

@api_router.get("/teacher/analytics/{subject_id}")
async def get_analytics(subject_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    
    assessments = await db.assessments.find(
        {"subject_id": subject_id, "status": "completed"},
        {"_id": 0}
    ).to_list(1000)
    
    analysis = await db.student_analysis.find(
        {"subject_id": subject_id},
        {"_id": 0}
    ).to_list(1000)
    
    total_students = len(set([a["student_id"] for a in assessments]))
    avg_score = sum([a.get("score", 0) for a in assessments]) / max(len(assessments), 1)
    avg_literacy = sum([a.get("literacy_score", 0) for a in analysis]) / max(len(analysis), 1)
    avg_numeracy = sum([a.get("numeracy_score", 0) for a in analysis]) / max(len(analysis), 1)
    
    classifications = {"Low": 0, "Medium": 0, "High": 0}
    for a in analysis:
        classifications[a.get("classification", "Medium")] += 1
    
    recommendations = {"Remedial": 0, "Reinforcement": 0, "Enrichment": 0}
    for a in analysis:
        recommendations[a.get("recommendation", "Reinforcement")] += 1
    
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
    total_parents = await db.users.count_documents({"role": "parent"})
    total_subjects = await db.subjects.count_documents({})
    total_questions = await db.questions.count_documents({})
    total_materials = await db.learning_materials.count_documents({})
    total_assessments = await db.assessments.count_documents({"status": "completed"})
    total_integrity_issues = await db.integrity_logs.count_documents({})
    total_badges_earned = await db.badges.count_documents({})
    
    return {
        "users": {
            "students": total_students,
            "teachers": total_teachers,
            "admins": total_admins,
            "parents": total_parents,
            "total": total_students + total_teachers + total_admins + total_parents
        },
        "content": {
            "subjects": total_subjects,
            "questions": total_questions,
            "materials": total_materials
        },
        "activity": {
            "assessments": total_assessments,
            "integrity_issues": total_integrity_issues,
            "badges_earned": total_badges_earned
        }
    }

# ===================== SEED DATA =====================

@api_router.post("/seed")
async def seed_database():
    """Seed database with ANBK-style questions"""
    
    existing = await db.subjects.find_one({})
    if existing:
        return {"message": "Database sudah memiliki data"}
    
    # Create subjects
    subjects = [
        SubjectModel(
            id="subject-ipa",
            name="IPA SMP",
            code="IPA",
            description="Literasi Sains - Asesmen Nasional Berbasis Komputer"
        ),
        SubjectModel(
            id="subject-informatika",
            name="Informatika",
            code="INF",
            description="Informatika Fase D - Computational Thinking & Digital Literacy"
        )
    ]
    
    for subject in subjects:
        await db.subjects.insert_one(subject.model_dump())
    
    # ===================== ANBK IPA QUESTIONS (with Stimulus) =====================
    ipa_questions = []
    
    # STIMULUS 1: Ekosistem Mangrove
    stimulus_1 = """BACALAH TEKS BERIKUT!

Ekosistem Mangrove di Pesisir Balikpapan

Hutan mangrove merupakan ekosistem yang unik karena tumbuh di daerah pasang surut air laut. Di pesisir Balikpapan, terdapat sekitar 1.200 hektar hutan mangrove yang berfungsi sebagai:
1. Pelindung pantai dari abrasi
2. Tempat berkembang biak ikan dan udang
3. Penyerap karbon dioksida
4. Habitat berbagai jenis burung

Data menunjukkan bahwa dalam 10 tahun terakhir, luas hutan mangrove di Balikpapan berkurang 15% akibat pembangunan dan pencemaran. Pemerintah kota telah menetapkan kawasan konservasi mangrove seluas 500 hektar untuk dilindungi."""
    
    ipa_questions.extend([
        {"subject_id": "subject-ipa", "topic": "Ekosistem", "stimulus": stimulus_1, "stimulus_id": "stim-ipa-1",
            "question_text": "Berdasarkan teks, fungsi utama hutan mangrove yang berkaitan dengan perubahan iklim adalah...",
            "options": ["Pelindung pantai dari abrasi", "Tempat berkembang biak ikan", "Penyerap karbon dioksida", "Habitat berbagai jenis burung"],
            "correct_answer": 2, "explanation": "Penyerapan karbon dioksida berkaitan langsung dengan perubahan iklim karena CO2 adalah gas rumah kaca.",
            "difficulty": "medium", "question_type": "literacy", "cognitive_level": "interpretasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Ekosistem", "stimulus": stimulus_1, "stimulus_id": "stim-ipa-1",
            "question_text": "Jika luas awal hutan mangrove adalah 1.200 hektar dan berkurang 15%, maka luas yang tersisa adalah...",
            "options": ["1.020 hektar", "1.080 hektar", "1.050 hektar", "1.000 hektar"],
            "correct_answer": 0, "explanation": "1.200 - (15% × 1.200) = 1.200 - 180 = 1.020 hektar",
            "difficulty": "easy", "question_type": "numeracy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Ekosistem", "stimulus": stimulus_1, "stimulus_id": "stim-ipa-1",
            "question_text": "Berapa persen dari total luas mangrove yang ditetapkan sebagai kawasan konservasi?",
            "options": ["Sekitar 42%", "Sekitar 50%", "Sekitar 35%", "Sekitar 25%"],
            "correct_answer": 0, "explanation": "500/1.200 × 100% = 41,67% ≈ 42%",
            "difficulty": "medium", "question_type": "numeracy", "cognitive_level": "interpretasi", "created_by": "system"},
    ])
    
    # STIMULUS 2: Tabel Sampah
    stimulus_2 = """PERHATIKAN TABEL BERIKUT!

Data Produksi Sampah Harian di Kota Balikpapan (dalam ton)

| Jenis Sampah    | 2022  | 2023  | 2024  |
|-----------------|-------|-------|-------|
| Organik         | 280   | 295   | 310   |
| Plastik         | 120   | 135   | 150   |
| Kertas          | 80    | 75    | 70    |
| Logam           | 40    | 42    | 45    |
| Lainnya         | 80    | 88    | 95    |
| TOTAL           | 600   | 635   | 670   |

Keterangan: Data dari Dinas Lingkungan Hidup Kota Balikpapan"""
    
    ipa_questions.extend([
        {"subject_id": "subject-ipa", "topic": "Lingkungan", "stimulus": stimulus_2, "stimulus_id": "stim-ipa-2",
            "question_text": "Berdasarkan tabel, jenis sampah yang mengalami penurunan setiap tahun adalah...",
            "options": ["Organik", "Plastik", "Kertas", "Logam"],
            "correct_answer": 2, "explanation": "Sampah kertas menurun dari 80 (2022) → 75 (2023) → 70 (2024)",
            "difficulty": "easy", "question_type": "literacy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Lingkungan", "stimulus": stimulus_2, "stimulus_id": "stim-ipa-2",
            "question_text": "Persentase sampah plastik terhadap total sampah pada tahun 2024 adalah...",
            "options": ["Sekitar 18%", "Sekitar 22%", "Sekitar 25%", "Sekitar 15%"],
            "correct_answer": 1, "explanation": "150/670 × 100% = 22,38% ≈ 22%",
            "difficulty": "medium", "question_type": "numeracy", "cognitive_level": "interpretasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Lingkungan", "stimulus": stimulus_2, "stimulus_id": "stim-ipa-2",
            "question_text": "Jika tren kenaikan sampah total berlanjut, prediksi total sampah tahun 2025 adalah sekitar...",
            "options": ["700 ton", "705 ton", "690 ton", "720 ton"],
            "correct_answer": 1, "explanation": "Kenaikan rata-rata 35 ton/tahun. Prediksi 2025: 670 + 35 = 705 ton",
            "difficulty": "hard", "question_type": "numeracy", "cognitive_level": "evaluasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Lingkungan", "stimulus": stimulus_2, "stimulus_id": "stim-ipa-2",
            "question_text": "Kesimpulan yang TEPAT berdasarkan data tabel adalah...",
            "options": ["Kesadaran mendaur ulang kertas meningkat", "Penggunaan plastik menurun drastis", "Total sampah cenderung menurun", "Sampah logam terbanyak"],
            "correct_answer": 0, "explanation": "Penurunan sampah kertas menunjukkan peningkatan daur ulang kertas.",
            "difficulty": "hard", "question_type": "literacy", "cognitive_level": "evaluasi", "created_by": "system"},
    ])
    
    # STIMULUS 3: Percobaan Amilum
    stimulus_3 = """BACALAH TEKS PROSEDUR BERIKUT!

Percobaan: Menguji Kandungan Amilum pada Makanan

Tujuan: Mengetahui keberadaan amilum (pati) dalam berbagai jenis makanan

Alat dan Bahan: Larutan iodin, pipet tetes, piring plastik
Sampel: nasi, roti, apel, telur rebus, kentang

Hasil Percobaan:
| Sampel      | Perubahan Warna    |
|-------------|-------------------|
| Nasi        | Biru kehitaman    |
| Roti        | Biru kehitaman    |
| Apel        | Tidak berubah     |
| Telur rebus | Tidak berubah     |
| Kentang     | Biru kehitaman    |

Keterangan: Warna biru kehitaman = mengandung amilum"""
    
    ipa_questions.extend([
        {"subject_id": "subject-ipa", "topic": "Zat dan Materi", "stimulus": stimulus_3, "stimulus_id": "stim-ipa-3",
            "question_text": "Berdasarkan hasil percobaan, makanan yang TIDAK mengandung amilum adalah...",
            "options": ["Nasi dan roti", "Apel dan telur rebus", "Kentang dan nasi", "Roti dan kentang"],
            "correct_answer": 1, "explanation": "Apel dan telur tidak berubah warna = tidak mengandung amilum.",
            "difficulty": "easy", "question_type": "literacy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Zat dan Materi", "stimulus": stimulus_3, "stimulus_id": "stim-ipa-3",
            "question_text": "Mengapa larutan iodin digunakan dalam percobaan ini?",
            "options": ["Untuk membunuh bakteri", "Sebagai indikator amilum", "Untuk mengawetkan", "Sebagai penambah rasa"],
            "correct_answer": 1, "explanation": "Iodin adalah indikator yang bereaksi dengan amilum menghasilkan warna biru kehitaman.",
            "difficulty": "medium", "question_type": "literacy", "cognitive_level": "interpretasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Zat dan Materi", "stimulus": stimulus_3, "stimulus_id": "stim-ipa-3",
            "question_text": "Jika dilakukan percobaan pada singkong, prediksi hasil yang akan diperoleh adalah...",
            "options": ["Tidak berubah karena umbi", "Biru kehitaman karena mengandung amilum", "Merah karena protein", "Kuning karena lemak"],
            "correct_answer": 1, "explanation": "Singkong mengandung amilum seperti kentang, akan berwarna biru kehitaman.",
            "difficulty": "hard", "question_type": "literacy", "cognitive_level": "evaluasi", "created_by": "system"},
    ])
    
    # STIMULUS 4: Sistem Pencernaan
    stimulus_4 = """PERHATIKAN INFORMASI BERIKUT!

Perjalanan Makanan dalam Sistem Pencernaan Manusia

[MULUT] → 30 detik - Makanan dikunyah, enzim amilase
[KERONGKONGAN] → 10 detik - Gerak peristaltik
[LAMBUNG] → 2-4 jam - Asam lambung, enzim pepsin
[USUS HALUS] → 3-5 jam - Penyerapan nutrisi
[USUS BESAR] → 12-36 jam - Penyerapan air, pembentukan feses

Total waktu pencernaan: 18-40 jam"""
    
    ipa_questions.extend([
        {"subject_id": "subject-ipa", "topic": "Sistem Organ", "stimulus": stimulus_4, "stimulus_id": "stim-ipa-4",
            "question_text": "Organ pencernaan yang membutuhkan waktu paling lama adalah...",
            "options": ["Mulut", "Lambung", "Usus halus", "Usus besar"],
            "correct_answer": 3, "explanation": "Usus besar membutuhkan 12-36 jam, paling lama.",
            "difficulty": "easy", "question_type": "literacy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Sistem Organ", "stimulus": stimulus_4, "stimulus_id": "stim-ipa-4",
            "question_text": "Enzim amilase di mulut berfungsi untuk mencerna...",
            "options": ["Protein → asam amino", "Lemak → asam lemak", "Amilum → maltosa", "Vitamin → energi"],
            "correct_answer": 2, "explanation": "Enzim amilase mengubah amilum (pati) menjadi maltosa (gula).",
            "difficulty": "medium", "question_type": "literacy", "cognitive_level": "interpretasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Sistem Organ", "stimulus": stimulus_4, "stimulus_id": "stim-ipa-4",
            "question_text": "Jika makan pukul 12.00, sisa makanan kemungkinan dikeluarkan pada...",
            "options": ["Pukul 18.00 hari sama", "Pukul 06.00 keesokan hari", "Pukul 12.00 keesokan hari", "Pukul 18.00 dua hari kemudian"],
            "correct_answer": 1, "explanation": "Waktu 18 jam → 12.00 + 18 jam = 06.00 keesokan hari.",
            "difficulty": "hard", "question_type": "numeracy", "cognitive_level": "evaluasi", "created_by": "system"},
    ])
    
    # STIMULUS 5: Data Penduduk
    stimulus_5 = """PERHATIKAN DATA BERIKUT!

Data Jumlah Penduduk Kecamatan Balikpapan Selatan

Tahun 2020: 85.000 jiwa
Tahun 2021: 88.000 jiwa
Tahun 2022: 91.500 jiwa
Tahun 2023: 95.000 jiwa
Tahun 2024: 99.000 jiwa

Luas wilayah: 50 km²
Target kepadatan maksimal: 2.500 jiwa/km²"""
    
    ipa_questions.extend([
        {"subject_id": "subject-ipa", "topic": "Pengukuran", "stimulus": stimulus_5, "stimulus_id": "stim-ipa-5",
            "question_text": "Rata-rata pertambahan penduduk per tahun dari 2020-2024 adalah...",
            "options": ["3.000 jiwa", "3.500 jiwa", "4.000 jiwa", "4.500 jiwa"],
            "correct_answer": 1, "explanation": "Pertambahan = 99.000 - 85.000 = 14.000 dalam 4 tahun = 3.500/tahun",
            "difficulty": "medium", "question_type": "numeracy", "cognitive_level": "interpretasi", "created_by": "system"},
        {"subject_id": "subject-ipa", "topic": "Pengukuran", "stimulus": stimulus_5, "stimulus_id": "stim-ipa-5",
            "question_text": "Kepadatan penduduk pada tahun 2024 adalah...",
            "options": ["1.780 jiwa/km²", "1.880 jiwa/km²", "1.980 jiwa/km²", "2.080 jiwa/km²"],
            "correct_answer": 2, "explanation": "Kepadatan = 99.000/50 = 1.980 jiwa/km²",
            "difficulty": "easy", "question_type": "numeracy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
    ])
    
    # ===================== ANBK INFORMATIKA QUESTIONS =====================
    inf_questions = []
    
    # STIMULUS INF 1: Flowchart
    stimulus_inf_1 = """PERHATIKAN FLOWCHART BERIKUT!

[MULAI]
    ↓
[Input: bilangan A]
    ↓
[Apakah A > 0?] ─── TIDAK ──→ [Cetak "NEGATIF atau NOL"]
    │                                    ↓
   YA                              [SELESAI]
    ↓
[Apakah A mod 2 = 0?] ─── TIDAK ──→ [Cetak "POSITIF GANJIL"]
    │                                         ↓
   YA                                   [SELESAI]
    ↓
[Cetak "POSITIF GENAP"]
    ↓
[SELESAI]

Keterangan: mod = sisa pembagian"""
    
    inf_questions.extend([
        {"subject_id": "subject-informatika", "topic": "Algoritma", "stimulus": stimulus_inf_1, "stimulus_id": "stim-inf-1",
            "question_text": "Jika input A = 7, output yang dihasilkan adalah...",
            "options": ["NEGATIF atau NOL", "POSITIF GENAP", "POSITIF GANJIL", "Tidak ada output"],
            "correct_answer": 2, "explanation": "7 > 0 (YA), 7 mod 2 = 1 ≠ 0 (TIDAK), output 'POSITIF GANJIL'",
            "difficulty": "easy", "question_type": "literacy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Algoritma", "stimulus": stimulus_inf_1, "stimulus_id": "stim-inf-1",
            "question_text": "Input yang menghasilkan output 'POSITIF GENAP' adalah...",
            "options": ["-4", "0", "12", "15"],
            "correct_answer": 2, "explanation": "12 > 0 (YA), 12 mod 2 = 0 (YA), output 'POSITIF GENAP'",
            "difficulty": "medium", "question_type": "literacy", "cognitive_level": "interpretasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Algoritma", "stimulus": stimulus_inf_1, "stimulus_id": "stim-inf-1",
            "question_text": "Flowchart di atas merupakan contoh struktur...",
            "options": ["Sekuensial saja", "Percabangan bertingkat", "Perulangan", "Rekursi"],
            "correct_answer": 1, "explanation": "Ada dua kondisi (percabangan) yang bertingkat/nested.",
            "difficulty": "medium", "question_type": "literacy", "cognitive_level": "interpretasi", "created_by": "system"},
    ])
    
    # STIMULUS INF 2: Sistem Bilangan
    stimulus_inf_2 = """PERHATIKAN TABEL KONVERSI BERIKUT!

Konversi Bilangan Desimal ke Biner

| Desimal | Biner    |
|---------|----------|
| 0       | 0        |
| 1       | 1        |
| 2       | 10       |
| 3       | 11       |
| 4       | 100      |
| 5       | 101      |
| 6       | 110      |
| 7       | 111      |
| 8       | 1000     |

Rumus: Membagi berulang dengan 2, ambil sisa dari bawah ke atas."""
    
    inf_questions.extend([
        {"subject_id": "subject-informatika", "topic": "Sistem Digital", "stimulus": stimulus_inf_2, "stimulus_id": "stim-inf-2",
            "question_text": "Bilangan biner dari desimal 10 adalah...",
            "options": ["1001", "1010", "1011", "1100"],
            "correct_answer": 1, "explanation": "10 = 8+2 = 1010 dalam biner",
            "difficulty": "easy", "question_type": "numeracy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Sistem Digital", "stimulus": stimulus_inf_2, "stimulus_id": "stim-inf-2",
            "question_text": "Hasil penjumlahan biner 101 + 11 adalah...",
            "options": ["1000", "1001", "1010", "1100"],
            "correct_answer": 0, "explanation": "101 (5) + 11 (3) = 1000 (8)",
            "difficulty": "medium", "question_type": "numeracy", "cognitive_level": "interpretasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Sistem Digital", "stimulus": stimulus_inf_2, "stimulus_id": "stim-inf-2",
            "question_text": "Berapa bit untuk merepresentasikan desimal 100?",
            "options": ["6 bit", "7 bit", "8 bit", "9 bit"],
            "correct_answer": 1, "explanation": "100 dalam biner = 1100100 (7 digit/bit)",
            "difficulty": "hard", "question_type": "numeracy", "cognitive_level": "evaluasi", "created_by": "system"},
    ])
    
    # STIMULUS INF 3: Media Sosial
    stimulus_inf_3 = """PERHATIKAN HASIL SURVEI BERIKUT!

Survei Penggunaan Media Sosial 200 Siswa SMP

| Platform    | Pengguna | Rata-rata Waktu/Hari |
|-------------|----------|---------------------|
| Instagram   | 156      | 2,5 jam             |
| TikTok      | 180      | 3,2 jam             |
| YouTube     | 172      | 2,8 jam             |
| WhatsApp    | 195      | 1,5 jam             |
| Twitter/X   | 45       | 0,8 jam             |

Catatan: Satu siswa bisa menggunakan lebih dari satu platform"""
    
    inf_questions.extend([
        {"subject_id": "subject-informatika", "topic": "Data Analysis", "stimulus": stimulus_inf_3, "stimulus_id": "stim-inf-3",
            "question_text": "Platform dengan persentase pengguna tertinggi adalah...",
            "options": ["Instagram", "TikTok", "YouTube", "WhatsApp"],
            "correct_answer": 3, "explanation": "WhatsApp = 195/200 = 97,5% (tertinggi)",
            "difficulty": "easy", "question_type": "numeracy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Data Analysis", "stimulus": stimulus_inf_3, "stimulus_id": "stim-inf-3",
            "question_text": "Total waktu penggunaan TikTok semua pengguna per hari adalah...",
            "options": ["540 jam", "576 jam", "612 jam", "640 jam"],
            "correct_answer": 1, "explanation": "180 pengguna × 3,2 jam = 576 jam",
            "difficulty": "medium", "question_type": "numeracy", "cognitive_level": "interpretasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Data Analysis", "stimulus": stimulus_inf_3, "stimulus_id": "stim-inf-3",
            "question_text": "Kesimpulan yang paling tepat adalah...",
            "options": ["Semua siswa pakai minimal 3 platform", "TikTok paling menyita waktu", "Twitter/X tidak populer di SMP", "WhatsApp untuk hiburan"],
            "correct_answer": 2, "explanation": "Twitter/X hanya 22,5% dengan waktu terendah.",
            "difficulty": "hard", "question_type": "literacy", "cognitive_level": "evaluasi", "created_by": "system"},
    ])
    
    # STIMULUS INF 4: Computational Thinking
    stimulus_inf_4 = """PERHATIKAN KASUS BERIKUT!

Masalah: Mencari Jalan Terpendek ke Sekolah

Rute yang tersedia dari rumah Dani ke sekolah:
- Rute A: Jalan Utama (2,5 km) - macet pagi (+15 menit)
- Rute B: Gang → Pasar (2,8 km) - pasar ramai (+10 menit)
- Rute C: Taman Kota (2,3 km) - hanya sepeda/jalan kaki
- Rute D: Perumahan (2,6 km) - selalu lancar

Kecepatan: Motor 30 km/jam, Sepeda 15 km/jam"""
    
    inf_questions.extend([
        {"subject_id": "subject-informatika", "topic": "Computational Thinking", "stimulus": stimulus_inf_4, "stimulus_id": "stim-inf-4",
            "question_text": "Jika Dani naik sepeda, rute tercepat adalah...",
            "options": ["Rute A", "Rute B", "Rute C", "Rute D"],
            "correct_answer": 2, "explanation": "Rute C (2,3 km) paling pendek = 2,3/15 × 60 = 9,2 menit",
            "difficulty": "medium", "question_type": "numeracy", "cognitive_level": "interpretasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Computational Thinking", "stimulus": stimulus_inf_4, "stimulus_id": "stim-inf-4",
            "question_text": "Jika naik motor pagi hari, rute paling efisien adalah...",
            "options": ["Rute A", "Rute B", "Rute C", "Rute D"],
            "correct_answer": 3, "explanation": "Motor tidak bisa Rute C. Rute D (5,2 menit) paling cepat.",
            "difficulty": "hard", "question_type": "numeracy", "cognitive_level": "evaluasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Computational Thinking", "stimulus": stimulus_inf_4, "stimulus_id": "stim-inf-4",
            "question_text": "Langkah berpikir komputasional yang dilakukan adalah...",
            "options": ["Abstraksi", "Dekomposisi", "Pengenalan pola", "Algoritma"],
            "correct_answer": 0, "explanation": "Abstraksi: fokus pada jarak dan waktu, abaikan detail tidak relevan.",
            "difficulty": "medium", "question_type": "literacy", "cognitive_level": "interpretasi", "created_by": "system"},
    ])
    
    # STIMULUS INF 5: Keamanan Digital
    stimulus_inf_5 = """BACALAH KASUS BERIKUT!

Kasus Keamanan Digital

Rina menerima pesan WhatsApp dari nomor tidak dikenal:

"Selamat! Nomor Anda terpilih mendapat hadiah Rp 10.000.000 dari program TELKOMSEL PEDULI. Untuk klaim hadiah, klik link berikut dan masukkan:
- Nomor KTP
- Nomor rekening bank
- PIN ATM
Link: http://telk0msel-hadiah.xyz/klaim"

Ciri pesan mencurigakan:
1. Pengirim tidak dikenal
2. Menjanjikan hadiah besar tanpa konteks
3. Meminta data pribadi sensitif
4. Link mencurigakan (domain .xyz, ejaan salah)"""
    
    inf_questions.extend([
        {"subject_id": "subject-informatika", "topic": "Digital Citizenship", "stimulus": stimulus_inf_5, "stimulus_id": "stim-inf-5",
            "question_text": "Tindakan yang PALING TEPAT dilakukan Rina adalah...",
            "options": ["Klik link untuk memastikan", "Balas menanyakan detail", "Abaikan dan blokir nomor", "Bagikan ke grup"],
            "correct_answer": 2, "explanation": "Pesan mencurigakan diabaikan dan nomor diblokir.",
            "difficulty": "easy", "question_type": "literacy", "cognitive_level": "evaluasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Digital Citizenship", "stimulus": stimulus_inf_5, "stimulus_id": "stim-inf-5",
            "question_text": "Jenis kejahatan siber pada kasus ini adalah...",
            "options": ["Hacking", "Phishing", "Malware", "DDoS Attack"],
            "correct_answer": 1, "explanation": "Phishing = penipuan untuk mencuri data dengan menyamar.",
            "difficulty": "medium", "question_type": "literacy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Digital Citizenship", "stimulus": stimulus_inf_5, "stimulus_id": "stim-inf-5",
            "question_text": "Ciri link palsu pada kasus ini adalah...",
            "options": ["Protokol http", "Domain .xyz dan ejaan 'telk0msel'", "Link terlalu panjang", "Tidak ada logo"],
            "correct_answer": 1, "explanation": "Domain .xyz bukan resmi dan 'telk0msel' dengan angka 0 = penipuan.",
            "difficulty": "medium", "question_type": "literacy", "cognitive_level": "interpretasi", "created_by": "system"},
    ])
    
    # STIMULUS INF 6: Statistik Nilai
    stimulus_inf_6 = """PERHATIKAN DATA BERIKUT!

Nilai Ulangan Harian IPA 30 Siswa Kelas 7B (sudah diurutkan):
45, 50, 55, 55, 60, 60, 60, 65, 65, 65,
65, 70, 70, 70, 70, 75, 75, 75, 75, 75,
80, 80, 80, 85, 85, 85, 90, 90, 95, 100

KKM (Kriteria Ketuntasan Minimal): 70"""
    
    inf_questions.extend([
        {"subject_id": "subject-informatika", "topic": "Data Analysis", "stimulus": stimulus_inf_6, "stimulus_id": "stim-inf-6",
            "question_text": "Median dari data nilai tersebut adalah...",
            "options": ["70", "72,5", "75", "77,5"],
            "correct_answer": 1, "explanation": "Median = (data ke-15 + data ke-16)/2 = (70+75)/2 = 72,5",
            "difficulty": "medium", "question_type": "numeracy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Data Analysis", "stimulus": stimulus_inf_6, "stimulus_id": "stim-inf-6",
            "question_text": "Modus dari data nilai tersebut adalah...",
            "options": ["65", "70", "75", "80"],
            "correct_answer": 2, "explanation": "Nilai 75 muncul 5 kali (paling banyak).",
            "difficulty": "easy", "question_type": "numeracy", "cognitive_level": "menemukan_informasi", "created_by": "system"},
        {"subject_id": "subject-informatika", "topic": "Data Analysis", "stimulus": stimulus_inf_6, "stimulus_id": "stim-inf-6",
            "question_text": "Persentase siswa yang TUNTAS (≥ KKM) adalah...",
            "options": ["60%", "63,3%", "66,7%", "70%"],
            "correct_answer": 2, "explanation": "Siswa tuntas (≥70) = 20. Persentase = 20/30 × 100% = 66,7%",
            "difficulty": "medium", "question_type": "numeracy", "cognitive_level": "interpretasi", "created_by": "system"},
    ])
    
    # Insert all questions
    all_questions = []
    for q in ipa_questions + inf_questions:
        q["id"] = str(uuid.uuid4())
        q["created_at"] = datetime.now(timezone.utc).isoformat()
        all_questions.append(q)
        await db.questions.insert_one(q)
    
    # Create learning materials
    materials = [
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-ipa", title="Ekosistem dan Lingkungan",
            content="Ekosistem adalah hubungan timbal balik antara makhluk hidup dengan lingkungannya. Komponen biotik (hidup) dan abiotik (tak hidup) saling berinteraksi. Mangrove, hutan, dan laut adalah contoh ekosistem penting yang harus dijaga.",
            topic="Ekosistem", material_type="literacy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-ipa", title="Sistem Pencernaan Manusia",
            content="Sistem pencernaan mengubah makanan menjadi nutrisi. Dimulai dari mulut (enzim amilase), lambung (pepsin), usus halus (penyerapan), hingga usus besar (feses). Total waktu 18-40 jam.",
            topic="Sistem Organ", material_type="literacy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-ipa", title="Uji Zat Makanan",
            content="Amilum diuji dengan iodin (biru kehitaman). Protein dengan biuret (ungu). Lemak dengan kertas (transparan). Glukosa dengan benedict (merah bata).",
            topic="Zat dan Materi", material_type="literacy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-informatika", title="Berpikir Komputasional",
            content="Computational Thinking: (1) Dekomposisi - pecah masalah, (2) Pengenalan Pola - cari kesamaan, (3) Abstraksi - fokus hal penting, (4) Algoritma - langkah penyelesaian.",
            topic="Computational Thinking", material_type="literacy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-informatika", title="Algoritma dan Flowchart",
            content="Algoritma: langkah logis menyelesaikan masalah. Flowchart: diagram alir. Simbol: oval (mulai/selesai), persegi (proses), belah ketupat (keputusan), jajar genjang (input/output).",
            topic="Algoritma", material_type="literacy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-informatika", title="Sistem Bilangan Biner",
            content="Komputer pakai biner (0,1). Konversi: bagi 2 berulang, ambil sisa dari bawah. Contoh: 10 = 1010. 1 byte = 8 bit. 1 KB = 1024 byte.",
            topic="Sistem Digital", material_type="numeracy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-informatika", title="Keamanan Digital",
            content="Waspada phishing: penipuan mencuri data. Ciri: pengirim tak dikenal, hadiah besar, minta data sensitif, link mencurigakan. Password kuat: kombinasi huruf, angka, simbol.",
            topic="Digital Citizenship", material_type="literacy", created_by="system"),
    ]
    
    for m in materials:
        await db.learning_materials.insert_one(m.model_dump())
    
    # Create demo users
    demo_users = [
        {"id": "admin-1", "email": "admin@smpn1balikpapan.sch.id", "name": "Administrator",
            "role": "admin", "subject": None, "child_id": None, "password": hash_password("admin123"),
            "xp": 0, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "teacher-ipa", "email": "guru.ipa@smpn1balikpapan.sch.id", "name": "Budi Santoso",
            "role": "teacher", "subject": "IPA SMP", "child_id": None, "password": hash_password("guru123"),
            "xp": 0, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "teacher-inf", "email": "guru.informatika@smpn1balikpapan.sch.id", "name": "Siti Rahayu",
            "role": "teacher", "subject": "Informatika", "child_id": None, "password": hash_password("guru123"),
            "xp": 0, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "student-1", "email": "siswa1@smpn1balikpapan.sch.id", "name": "Ahmad Fauzi",
            "role": "student", "subject": None, "child_id": None, "password": hash_password("siswa123"),
            "xp": 150, "level": 2, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "student-2", "email": "siswa2@smpn1balikpapan.sch.id", "name": "Siti Aminah",
            "role": "student", "subject": None, "child_id": None, "password": hash_password("siswa123"),
            "xp": 280, "level": 3, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "student-3", "email": "siswa3@smpn1balikpapan.sch.id", "name": "Budi Pratama",
            "role": "student", "subject": None, "child_id": None, "password": hash_password("siswa123"),
            "xp": 50, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "parent-1", "email": "orangtua1@gmail.com", "name": "Ibu Aminah",
            "role": "parent", "subject": None, "child_id": "student-1", "password": hash_password("parent123"),
            "xp": 0, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
    ]
    
    for user in demo_users:
        existing = await db.users.find_one({"email": user["email"]})
        if not existing:
            await db.users.insert_one(user)
    
    return {
        "message": "Database berhasil di-seed dengan soal ANBK",
        "data": {
            "subjects": len(subjects),
            "questions": len(all_questions),
            "materials": len(materials),
            "users": len(demo_users)
        }
    }
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Ekosistem",
            question_text="Dalam rantai makanan: Padi → Tikus → Ular → Elang, yang disebut konsumen tingkat II adalah...",
            options=["Padi", "Tikus", "Ular", "Elang"],
            correct_answer=2, explanation="Ular memakan tikus (konsumen I), sehingga ular adalah konsumen tingkat II.",
            difficulty="medium", question_type="literacy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Ekosistem",
            question_text="Hubungan simbiosis antara bunga dan lebah disebut simbiosis...",
            options=["Parasitisme", "Komensalisme", "Mutualisme", "Predasi"],
            correct_answer=2, explanation="Mutualisme karena keduanya saling menguntungkan: lebah mendapat nektar, bunga terbantu penyerbukan.",
            difficulty="easy", question_type="literacy", created_by="system"),
        # SISTEM PENCERNAAN - Literacy
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Sistem Pencernaan",
            question_text="Organ yang menyimpan empedu untuk membantu pencernaan lemak adalah...",
            options=["Lambung", "Pankreas", "Kantung empedu", "Usus besar"],
            correct_answer=2, explanation="Kantung empedu menyimpan empedu yang diproduksi hati untuk mencerna lemak.",
            difficulty="medium", question_type="literacy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Sistem Pencernaan",
            question_text="Pencernaan kimiawi pertama kali terjadi di...",
            options=["Mulut", "Kerongkongan", "Lambung", "Usus halus"],
            correct_answer=0, explanation="Di mulut terjadi pencernaan kimiawi oleh enzim amilase yang mengubah amilum menjadi maltosa.",
            difficulty="medium", question_type="literacy", created_by="system"),
        # KLASIFIKASI - Literacy
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Klasifikasi Makhluk Hidup",
            question_text="Kucing dan harimau memiliki ciri mirip (cakar, gigi taring). Kesimpulannya adalah...",
            options=["Tidak ada hubungan kekerabatan", "Termasuk famili yang sama", "Harimau nenek moyang kucing", "Kucing lebih besar"],
            correct_answer=1, explanation="Kesamaan ciri morfologi menunjukkan kucing dan harimau termasuk famili Felidae.",
            difficulty="medium", question_type="literacy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Klasifikasi Makhluk Hidup",
            question_text="Lumut termasuk kelompok tumbuhan yang...",
            options=["Berpembuluh dan berbiji", "Tidak berpembuluh", "Berbiji terbuka", "Berbiji tertutup"],
            correct_answer=1, explanation="Lumut adalah tumbuhan tidak berpembuluh (non-vascular) dan tidak berbiji.",
            difficulty="easy", question_type="literacy", created_by="system"),
        # PENGUKURAN - Numeracy
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Pengukuran",
            question_text="Massa 2,5 kg dan volume 500 cm³. Massa jenis benda tersebut adalah...",
            options=["0,005 g/cm³", "5 g/cm³", "0,5 g/cm³", "50 g/cm³"],
            correct_answer=1, explanation="Massa jenis = 2500g / 500cm³ = 5 g/cm³",
            difficulty="medium", question_type="numeracy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Pengukuran",
            question_text="Panjang meja 1,5 m. Jika diukur dalam cm, panjangnya adalah...",
            options=["15 cm", "150 cm", "1500 cm", "0,15 cm"],
            correct_answer=1, explanation="1 m = 100 cm, jadi 1,5 m = 150 cm",
            difficulty="easy", question_type="numeracy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Pengukuran",
            question_text="Volume balok dengan p=10cm, l=5cm, t=4cm adalah...",
            options=["100 cm³", "200 cm³", "150 cm³", "80 cm³"],
            correct_answer=1, explanation="V = p × l × t = 10 × 5 × 4 = 200 cm³",
            difficulty="easy", question_type="numeracy", created_by="system"),
        # SUHU DAN KALOR - Numeracy
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Suhu dan Kalor",
            question_text="Suhu air naik dari 0°C ke 100°C dalam 10 menit. Laju kenaikan suhu adalah...",
            options=["5°C/menit", "10°C/menit", "15°C/menit", "20°C/menit"],
            correct_answer=1, explanation="Laju = (100-0)/10 = 10°C/menit",
            difficulty="easy", question_type="numeracy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Suhu dan Kalor",
            question_text="Suhu 37°C dikonversi ke Fahrenheit adalah... (°F = 9/5 × °C + 32)",
            options=["98,6°F", "100°F", "96,8°F", "95°F"],
            correct_answer=0, explanation="°F = (9/5 × 37) + 32 = 66,6 + 32 = 98,6°F",
            difficulty="hard", question_type="numeracy", created_by="system"),
        # GERAK DAN GAYA - Numeracy
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Gerak dan Gaya",
            question_text="Mobil menempuh 120 km dalam 2 jam. Kecepatan rata-rata mobil adalah...",
            options=["30 km/jam", "60 km/jam", "90 km/jam", "120 km/jam"],
            correct_answer=1, explanation="Kecepatan = jarak/waktu = 120/2 = 60 km/jam",
            difficulty="easy", question_type="numeracy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-ipa", topic="Gerak dan Gaya",
            question_text="Gaya 50 N digunakan untuk mendorong benda bermassa 10 kg. Percepatan benda adalah... (F=ma)",
            options=["5 m/s²", "500 m/s²", "0,5 m/s²", "50 m/s²"],
            correct_answer=0, explanation="a = F/m = 50/10 = 5 m/s²",
            difficulty="medium", question_type="numeracy", created_by="system"),
    ]
    
    # ===================== INFORMATIKA QUESTIONS =====================
    inf_questions = [
        # COMPUTATIONAL THINKING - Literacy
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Computational Thinking",
            question_text="Langkah pertama dalam berpikir komputasional adalah...",
            options=["Menulis kode program", "Dekomposisi - memecah masalah", "Menjalankan program", "Membeli komputer"],
            correct_answer=1, explanation="Dekomposisi adalah langkah pertama untuk memecah masalah besar menjadi sub-masalah.",
            difficulty="easy", question_type="literacy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Computational Thinking",
            question_text="Pengenalan pola dalam computational thinking bertujuan untuk...",
            options=["Membuat program lebih panjang", "Menemukan kesamaan dalam masalah", "Menghapus data", "Memperlambat komputer"],
            correct_answer=1, explanation="Pattern recognition membantu menemukan kesamaan yang bisa digunakan untuk solusi efisien.",
            difficulty="medium", question_type="literacy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Computational Thinking",
            question_text="Abstraksi dalam pemrograman berarti...",
            options=["Menambah detail yang tidak perlu", "Fokus pada hal penting, abaikan detail tidak relevan", "Membuat program rumit", "Menghapus semua kode"],
            correct_answer=1, explanation="Abstraksi membantu fokus pada informasi penting dan mengabaikan detail yang tidak relevan.",
            difficulty="medium", question_type="literacy", created_by="system"),
        # ALGORITMA - Literacy
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Algoritma",
            question_text="Algoritma: Input A,B → Jika A>B cetak A, jika tidak cetak B. Algoritma ini untuk...",
            options=["Menjumlahkan", "Mencari terkecil", "Mencari terbesar", "Mengurangi"],
            correct_answer=2, explanation="Algoritma membandingkan dan mencetak nilai yang lebih besar.",
            difficulty="medium", question_type="literacy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Algoritma",
            question_text="Flowchart dengan bentuk belah ketupat menunjukkan...",
            options=["Proses", "Input/Output", "Keputusan/Kondisi", "Mulai/Selesai"],
            correct_answer=2, explanation="Belah ketupat (diamond) dalam flowchart menunjukkan percabangan/keputusan.",
            difficulty="easy", question_type="literacy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Algoritma",
            question_text="Pseudocode 'FOR i = 1 TO 5' akan melakukan perulangan sebanyak...",
            options=["4 kali", "5 kali", "6 kali", "1 kali"],
            correct_answer=1, explanation="Perulangan dari 1 sampai 5 berarti 5 kali iterasi.",
            difficulty="easy", question_type="literacy", created_by="system"),
        # DIGITAL CITIZENSHIP - Literacy
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Digital Citizenship",
            question_text="Contoh perilaku digital yang baik adalah...",
            options=["Membagikan password", "Menyebarkan berita tanpa verifikasi", "Menghormati hak cipta dan privasi", "Mengunduh software bajakan"],
            correct_answer=2, explanation="Digital citizenship yang baik mencakup menghormati hak cipta dan privasi orang lain.",
            difficulty="easy", question_type="literacy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Digital Citizenship",
            question_text="Phishing adalah...",
            options=["Olahraga memancing", "Penipuan untuk mencuri data pribadi", "Jenis virus komputer", "Aplikasi editing foto"],
            correct_answer=1, explanation="Phishing adalah upaya penipuan untuk mendapatkan informasi sensitif dengan menyamar sebagai entitas terpercaya.",
            difficulty="medium", question_type="literacy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Digital Citizenship",
            question_text="Password yang kuat sebaiknya...",
            options=["Menggunakan tanggal lahir", "Sama dengan username", "Kombinasi huruf, angka, simbol", "Hanya 4 karakter"],
            correct_answer=2, explanation="Password kuat menggunakan kombinasi huruf besar-kecil, angka, dan simbol minimal 8 karakter.",
            difficulty="easy", question_type="literacy", created_by="system"),
        # DATA ANALYSIS - Numeracy
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Data Analysis",
            question_text="Dari data: 75, 80, 85, 90, 70. Rata-rata adalah...",
            options=["75", "80", "85", "90"],
            correct_answer=1, explanation="Rata-rata = (75+80+85+90+70)/5 = 400/5 = 80",
            difficulty="easy", question_type="numeracy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Data Analysis",
            question_text="Dari data: 3, 5, 7, 9, 11. Median adalah...",
            options=["5", "7", "9", "35"],
            correct_answer=1, explanation="Median adalah nilai tengah setelah diurutkan. Data sudah urut, nilai tengah adalah 7.",
            difficulty="easy", question_type="numeracy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Data Analysis",
            question_text="Dari data: 2, 3, 3, 4, 5, 3, 6. Modus adalah...",
            options=["2", "3", "4", "5"],
            correct_answer=1, explanation="Modus adalah nilai yang paling sering muncul. Angka 3 muncul 3 kali.",
            difficulty="easy", question_type="numeracy", created_by="system"),
        # SISTEM DIGITAL - Numeracy
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Sistem Digital",
            question_text="Bilangan biner 1010 dalam desimal adalah...",
            options=["8", "10", "12", "14"],
            correct_answer=1, explanation="1010 = 1×8 + 0×4 + 1×2 + 0×1 = 8 + 2 = 10",
            difficulty="medium", question_type="numeracy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Sistem Digital",
            question_text="Desimal 15 dalam biner adalah...",
            options=["1111", "1110", "1101", "1011"],
            correct_answer=0, explanation="15 = 8+4+2+1 = 1111 dalam biner",
            difficulty="medium", question_type="numeracy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Sistem Digital",
            question_text="1 byte sama dengan...",
            options=["4 bit", "8 bit", "16 bit", "32 bit"],
            correct_answer=1, explanation="1 byte = 8 bit",
            difficulty="easy", question_type="numeracy", created_by="system"),
        Question(id=str(uuid.uuid4()), subject_id="subject-informatika", topic="Sistem Digital",
            question_text="1 KB (Kilobyte) sama dengan...",
            options=["100 byte", "1000 byte", "1024 byte", "10000 byte"],
            correct_answer=2, explanation="1 KB = 2^10 = 1024 byte",
            difficulty="medium", question_type="numeracy", created_by="system"),
    ]
    
    # Insert all questions
    all_questions = ipa_questions + inf_questions
    for q in all_questions:
        await db.questions.insert_one(q.model_dump())
    
    # Create learning materials
    materials = [
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-ipa", title="Pengenalan Ekosistem",
            content="Ekosistem adalah suatu sistem ekologi yang terbentuk oleh hubungan timbal balik antara makhluk hidup dengan lingkungannya. Komponen ekosistem terdiri dari komponen biotik (makhluk hidup) dan abiotik (tak hidup). Dalam ekosistem terjadi aliran energi dan siklus materi.",
            topic="Ekosistem", material_type="literacy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-ipa", title="Sistem Pencernaan Manusia",
            content="Sistem pencernaan manusia terdiri dari saluran pencernaan (mulut, kerongkongan, lambung, usus halus, usus besar) dan kelenjar pencernaan (kelenjar ludah, hati, pankreas). Proses pencernaan dibagi menjadi pencernaan mekanik dan kimiawi.",
            topic="Sistem Pencernaan", material_type="literacy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-ipa", title="Pengukuran dalam IPA",
            content="Pengukuran adalah kegiatan membandingkan besaran dengan satuan. Besaran pokok: panjang (m), massa (kg), waktu (s), suhu (K), kuat arus (A), jumlah zat (mol), intensitas cahaya (cd). Alat ukur harus sesuai dengan besaran yang diukur.",
            topic="Pengukuran", material_type="numeracy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-informatika", title="Dasar Berpikir Komputasional",
            content="Berpikir komputasional adalah cara berpikir untuk menyelesaikan masalah dengan cara yang dapat diimplementasikan oleh komputer. Ada 4 pilar utama: Dekomposisi (memecah masalah), Pengenalan Pola, Abstraksi (fokus pada hal penting), dan Algoritma (langkah-langkah penyelesaian).",
            topic="Computational Thinking", material_type="literacy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-informatika", title="Pengenalan Algoritma",
            content="Algoritma adalah urutan langkah-langkah logis untuk menyelesaikan masalah. Algoritma dapat disajikan dalam bentuk deskripsi, pseudocode, atau flowchart. Algoritma yang baik harus: jelas, memiliki awal dan akhir, efektif, dan dapat menghasilkan output.",
            topic="Algoritma", material_type="literacy", created_by="system"),
        LearningMaterial(id=str(uuid.uuid4()), subject_id="subject-informatika", title="Sistem Bilangan Digital",
            content="Komputer menggunakan sistem bilangan biner (basis 2) dengan digit 0 dan 1. Konversi biner ke desimal: jumlahkan nilai posisi yang bernilai 1. Contoh: 1101 = 8+4+0+1 = 13. Setiap digit biner disebut bit, 8 bit = 1 byte.",
            topic="Sistem Digital", material_type="numeracy", created_by="system"),
    ]
    
    for m in materials:
        await db.learning_materials.insert_one(m.model_dump())
    
    # Create demo users
    demo_users = [
        {"id": "admin-1", "email": "admin@smpn1balikpapan.sch.id", "name": "Administrator",
            "role": "admin", "subject": None, "child_id": None, "password": hash_password("admin123"),
            "xp": 0, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "teacher-ipa", "email": "guru.ipa@smpn1balikpapan.sch.id", "name": "Budi Santoso",
            "role": "teacher", "subject": "IPA SMP", "child_id": None, "password": hash_password("guru123"),
            "xp": 0, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "teacher-inf", "email": "guru.informatika@smpn1balikpapan.sch.id", "name": "Siti Rahayu",
            "role": "teacher", "subject": "Informatika", "child_id": None, "password": hash_password("guru123"),
            "xp": 0, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "student-1", "email": "siswa1@smpn1balikpapan.sch.id", "name": "Ahmad Fauzi",
            "role": "student", "subject": None, "child_id": None, "password": hash_password("siswa123"),
            "xp": 150, "level": 2, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "student-2", "email": "siswa2@smpn1balikpapan.sch.id", "name": "Siti Aminah",
            "role": "student", "subject": None, "child_id": None, "password": hash_password("siswa123"),
            "xp": 280, "level": 3, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "student-3", "email": "siswa3@smpn1balikpapan.sch.id", "name": "Budi Pratama",
            "role": "student", "subject": None, "child_id": None, "password": hash_password("siswa123"),
            "xp": 50, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": "parent-1", "email": "orangtua1@gmail.com", "name": "Ibu Aminah",
            "role": "parent", "subject": None, "child_id": "student-1", "password": hash_password("parent123"),
            "xp": 0, "level": 1, "created_at": datetime.now(timezone.utc).isoformat()},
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
