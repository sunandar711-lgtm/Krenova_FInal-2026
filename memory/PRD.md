# PRD: Sistem Pembelajaran Penguatan Literasi dan Numerasi Berbasis AI
## LitNum AI - SMP Negeri 1 Balikpapan

### Original Problem Statement
Build a responsive full-stack web application for AI-based learning system targeting:
- SMP students (Grade 7)
- Teachers (IPA & Informatika)
- School admin

Core features:
1. AI-based Pre-Assessment Learning with Chatbot
2. Pre-assessment gate system (students CANNOT access Main Assessment until eligible)
3. Anti-cheating assessment mechanism (tab switching detection)
4. Teacher dashboard with analytics
5. Admin dashboard for user management

### User Personas
1. **Student** - Ahmad Fauzi (Grade 7)
   - Needs: Learn literacy & numeracy through AI chatbot, practice questions, take assessments
   - Pain points: Traditional learning methods, lack of immediate feedback

2. **Teacher** - Budi Santoso (IPA), Siti Rahayu (Informatika)
   - Needs: Monitor student progress, view analytics, add learning materials
   - Pain points: Difficulty tracking individual student readiness

3. **Admin** - Administrator
   - Needs: Manage users, view system statistics, oversee content
   - Pain points: Manual user management

### Core Requirements (Static)
- JWT-based authentication
- Role-based access control (student, teacher, admin)
- AI Chatbot with Gemini 3 Flash
- Pre-assessment progress tracking
- Adaptive practice questions
- Assessment with anti-cheating (tab detection)
- Teacher analytics dashboard
- Admin user management
- School branding (logo, footer)
- Responsive design (desktop, tablet, mobile)

### What's Been Implemented (Feb 15, 2026)
✅ Full authentication system with JWT
✅ Student dashboard with subject cards
✅ AI Chatbot using Gemini 3 Flash (Emergent LLM Key)
✅ Adaptive practice with question feedback
✅ Pre-assessment gate logic (chat interactions + practice completion)
✅ Main assessment with timer and anti-cheating
✅ Teacher dashboard with analytics charts
✅ Teacher content management (add materials & questions)
✅ Admin dashboard with user management
✅ Responsive UI design
✅ School logo and footer branding
✅ Sample questions for IPA and Informatika
✅ Student results and analysis page
✅ Integrity logging for violations

### Prioritized Backlog

**P0 (Critical) - Done**
- ✅ User authentication
- ✅ AI Chatbot integration
- ✅ Pre-assessment gate system
- ✅ Assessment with anti-cheating

**P1 (High Priority)**
- [ ] Email notifications for assessment completion
- [ ] PDF report generation for students
- [ ] Bulk user import (CSV)

**P2 (Medium Priority)**
- [ ] Parent dashboard access
- [ ] More question types (image-based, drag-drop)
- [ ] Gamification features (badges, leaderboard)

**P3 (Nice to have)**
- [ ] Mobile app version
- [ ] Integration with school information system
- [ ] Video content support

### Next Tasks
1. Add more sample questions to bank soal
2. Implement PDF report generation
3. Add email notification system
4. Create parent access portal
5. Add more gamification elements

### Technical Architecture
- Frontend: React + TailwindCSS + Shadcn/UI
- Backend: FastAPI + Motor (MongoDB)
- AI: Gemini 3 Flash via Emergent Integrations
- Auth: JWT with bcrypt password hashing

### API Endpoints
- `/api/auth/register` - User registration
- `/api/auth/login` - User login
- `/api/auth/me` - Get current user
- `/api/subjects` - Get subjects
- `/api/materials/{subject_id}` - Learning materials
- `/api/questions/{subject_id}` - Questions
- `/api/chat` - AI Chatbot
- `/api/pre-assessment/{subject_id}` - Pre-assessment progress
- `/api/practice/*` - Practice endpoints
- `/api/assessment/*` - Assessment endpoints
- `/api/teacher/*` - Teacher analytics
- `/api/admin/*` - Admin management
