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

### User Personas
1. **Student** - Ahmad Fauzi, Siti Aminah, Budi Pratama
2. **Teacher** - Budi Santoso (IPA), Siti Rahayu (Informatika)
3. **Admin** - Administrator
4. **Parent** - Ibu Aminah (linked to Ahmad Fauzi)

### What's Been Implemented (Feb 15, 2026)

**Phase 1 - Core Features:**
✅ JWT-based authentication with role-based access
✅ Student dashboard with subjects (IPA & Informatika)
✅ AI Chatbot using Gemini 3 Flash
✅ Pre-assessment gate logic
✅ Main assessment with anti-cheating
✅ Teacher dashboard with analytics
✅ Admin user management
✅ Responsive UI design

**Phase 2 - New Features (Feb 15):**
✅ 30 soal (14 IPA + 16 Informatika) - Literacy & Numeracy
✅ 6 materi pembelajaran
✅ Gamification system:
   - 12 unique badges
   - XP point system (100 XP per level)
   - Leaderboard (ranked by XP)
✅ Parent portal (read-only view of child progress)
✅ PDF Report generation for assessments
✅ Chatbot learning restriction (Pak Nandar message)
✅ 7 demo users including parent account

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
- Student: siswa1@smpn1balikpapan.sch.id / siswa123
- Teacher: guru.ipa@smpn1balikpapan.sch.id / guru123
- Admin: admin@smpn1balikpapan.sch.id / admin123
- Parent: orangtua1@gmail.com / parent123

### Tech Stack
- Frontend: React + TailwindCSS + Shadcn/UI
- Backend: FastAPI + Motor (MongoDB)
- AI: Gemini 3 Flash via Emergent Integrations
- PDF: ReportLab

### Prioritized Backlog
**P1 (High Priority)**
- [ ] Email notifications
- [ ] Bulk user import (CSV)
- [ ] More question types (image-based)

**P2 (Medium Priority)**
- [ ] Video content support
- [ ] Parent-teacher chat
- [ ] Achievement sharing

**P3 (Nice to have)**
- [ ] Mobile app version
- [ ] Integration with school SIS
- [ ] Multi-language support

### Next Tasks
1. Add email notification system
2. Implement more question types
3. Create parent-teacher communication
4. Add achievement sharing to social media
