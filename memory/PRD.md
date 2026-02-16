# PRD: Sistem Pembelajaran Penguatan Literasi dan Numerasi Berbasis AI
## LitNum AI - SMP Negeri 1 Balikpapan

### Original Problem Statement
Build a responsive full-stack web application for AI-based learning system with:
- AI Chatbot (Gemini 3 Flash) - HANYA jawab pertanyaan pembelajaran
- Pre-assessment gate system
- Anti-cheating assessment (tab detection)
- Teacher dashboard with analytics
- Gamification (Badge + Leaderboard + XP)
- Parent portal (read-only)
- PDF Report generation
- **ANBK Format questions** (stimulus-based questions with text, tables, images)

### User Personas
1. **Student** - Ahmad Fauzi, Siti Aminah, Budi Pratama
2. **Teacher** - Budi Santoso (IPA), Siti Rahayu (Informatika)
3. **Admin** - Administrator
4. **Parent** - Ibu Aminah (linked to Ahmad Fauzi)

### What's Been Implemented

**Phase 1 - Core Features:**
✅ JWT-based authentication with role-based access
✅ Student dashboard with subjects (IPA & Informatika)
✅ AI Chatbot using Gemini 3 Flash
✅ Pre-assessment gate logic
✅ Main assessment with anti-cheating
✅ Teacher dashboard with analytics
✅ Admin user management
✅ Responsive UI design

**Phase 2 - Extended Features:**
✅ 33 soal format ANBK (IPA + Informatika) - Literacy & Numeracy
✅ 7 materi pembelajaran
✅ Gamification system (12 badges, XP, Leaderboard)
✅ Parent portal (read-only view of child progress)
✅ PDF Report generation for assessments
✅ Chatbot learning restriction (Pak Nandar message)
✅ 7 demo users including parent account

**Phase 3 - ANBK Format (Implemented Dec 15, 2025):**
✅ Stimulus-based questions (text, tables, flowcharts)
✅ Questions grouped by stimulus_id
✅ ANBKStimulus component for rendering stimulus
✅ Practice page with ANBK format
✅ Assessment page with ANBK format
✅ Progress indicators: "Soal X dari Y (Stimulus X/Y)"
✅ Per-stimulus navigation: "Pertanyaan X/Y"

**Phase 4 - User Management Enhancement (Implemented Dec 16, 2025):**
✅ New admin account: Sunandar711@guru.smk.belajar.id
✅ Admin can add/delete users (Siswa, Guru, Orang Tua)
✅ Admin can change any user's password
✅ Student registration includes Kelas dropdown (7.6-7.11)
✅ Removed demo accounts display, replaced with "Rubrik Penilaian Siswa"
✅ Chatbot AI verifies student answers with praise/motivation

### ANBK Format Implementation Details

**Backend API Response Format:**
```json
{
  "format": "anbk",
  "questions": [...],  // Flat list for backward compatibility
  "stimulus_groups": [
    {
      "stimulus_id": "stim-ipa-1",
      "stimulus": "BACALAH TEKS BERIKUT!...",
      "stimulus_type": "text",
      "questions": [...]
    }
  ]
}
```

**Stimulus Types Supported:**
- Text (paragraphs, articles)
- Tables (markdown format converted to HTML)
- Flowcharts/Diagrams (ASCII art format)
- Lists (numbered, bulleted)

**Question Cognitive Levels (ANBK Standard):**
- menemukan_informasi (Finding Information)
- interpretasi (Interpretation)
- evaluasi (Evaluation)

### Badge System
| Badge | Description | XP |
|-------|-------------|-----|
| Penanya Pemula | First AI chat | 10 |
| Master Bertanya | 10 AI chats | 50 |
| Latihan Pertama | First practice | 15 |
| Pejuang Latihan | 10 practices | 75 |
| Nilai Sempurna | 100% practice | 100 |
| Penyelesai Asesmen | Complete assessment | 50 |
| Berprestasi Tinggi | High classification | 150 |
| Ahli Literasi | 80%+ literacy | 100 |
| Ahli Numerasi | 80%+ numeracy | 100 |
| Pembelajar Konsisten | 5 day streak | 200 |
| Master IPA | Master all IPA | 300 |
| Master Informatika | Master all INF | 300 |

### Demo Accounts
- Admin (Sunandar): Sunandar711@guru.smk.belajar.id / 123456
- Admin: admin@smpn1balikpapan.sch.id / admin123
- Student: siswa1@smpn1balikpapan.sch.id / siswa123
- Teacher: guru.ipa@smpn1balikpapan.sch.id / guru123
- Parent: orangtua1@gmail.com / parent123

### Tech Stack
- Frontend: React + TailwindCSS + Shadcn/UI
- Backend: FastAPI + Motor (MongoDB)
- AI: Gemini 3 Flash via Emergent Integrations
- PDF: ReportLab

### Key Files
- `/app/backend/server.py` - Main backend API
- `/app/frontend/src/components/ANBKStimulus.js` - Stimulus renderer
- `/app/frontend/src/pages/student/PracticePage.js` - Practice with ANBK
- `/app/frontend/src/pages/student/AssessmentPage.js` - Assessment with ANBK

### Prioritized Backlog
**P1 (High Priority)**
- [ ] Image support in stimulus (upload/URL)
- [ ] Complex multiple choice questions (more than one correct answer)
- [ ] True/False matching questions

**P2 (Medium Priority)**
- [ ] Email notifications
- [ ] Bulk user import (CSV)
- [ ] Video content support
- [ ] Parent-teacher chat

**P3 (Nice to have)**
- [ ] Mobile app version
- [ ] Integration with school SIS
- [ ] Multi-language support
- [ ] Achievement sharing to social media

### Next Tasks
1. Add image support for ANBK stimulus
2. Implement complex multiple choice (ANBK type: Pilihan Ganda Kompleks)
3. Add True/False matching questions (ANBK type: Menjodohkan)
4. Create teacher question editor with ANBK format
