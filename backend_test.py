import requests
import sys
import json
from datetime import datetime

class LitNumAPITester:
    def __init__(self, base_url="https://ai-literacy-learning.preview.emergentagent.com"):
        self.base_url = base_url
        self.tokens = {}  # Store tokens for different users
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None, user_type=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        # Add auth token if user_type specified
        if user_type and user_type in self.tokens:
            test_headers['Authorization'] = f'Bearer {self.tokens[user_type]}'
        
        if headers:
            test_headers.update(headers)

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    return True, response.json() if response.content else {}
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_detail = response.json()
                    print(f"   Error: {error_detail}")
                except:
                    print(f"   Response: {response.text[:200]}")
                self.failed_tests.append(f"{name}: Expected {expected_status}, got {response.status_code}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append(f"{name}: {str(e)}")
            return False, {}

    def test_health_check(self):
        """Test basic health endpoints"""
        print("\n=== HEALTH CHECK TESTS ===")
        
        # Test root endpoint
        self.run_test("Root Endpoint", "GET", "api/", 200)
        
        # Test health endpoint
        self.run_test("Health Check", "GET", "api/health", 200)

    def test_database_seeding(self):
        """Test database seeding"""
        print("\n=== DATABASE SEEDING ===")
        
        # Seed database
        success, response = self.run_test("Database Seeding", "POST", "api/seed", 200)
        if success:
            print(f"   Seeded: {response.get('data', {})}")

    def test_authentication(self):
        """Test authentication endpoints"""
        print("\n=== AUTHENTICATION TESTS ===")
        
        # Test student login
        success, response = self.run_test(
            "Student Login",
            "POST",
            "api/auth/login",
            200,
            data={"email": "siswa1@smpn1balikpapan.sch.id", "password": "siswa123"}
        )
        if success and 'access_token' in response:
            self.tokens['student'] = response['access_token']
            print(f"   Student token obtained: {response['access_token'][:20]}...")

        # Test parent login
        success, response = self.run_test(
            "Parent Login",
            "POST",
            "api/auth/login",
            200,
            data={"email": "orangtua1@gmail.com", "password": "parent123"}
        )
        if success and 'access_token' in response:
            self.tokens['parent'] = response['access_token']
            print(f"   Parent token obtained: {response['access_token'][:20]}...")

        # Test teacher login
        success, response = self.run_test(
            "Teacher Login",
            "POST",
            "api/auth/login",
            200,
            data={"email": "guru.ipa@smpn1balikpapan.sch.id", "password": "guru123"}
        )
        if success and 'access_token' in response:
            self.tokens['teacher'] = response['access_token']
            print(f"   Teacher token obtained: {response['access_token'][:20]}...")

        # Test admin login
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "api/auth/login",
            200,
            data={"email": "admin@smpn1balikpapan.sch.id", "password": "admin123"}
        )
        if success and 'access_token' in response:
            self.tokens['admin'] = response['access_token']
            print(f"   Admin token obtained: {response['access_token'][:20]}...")

        # Test invalid login
        self.run_test(
            "Invalid Login",
            "POST",
            "api/auth/login",
            401,
            data={"email": "invalid@test.com", "password": "wrong"}
        )

        # Test /me endpoint for student
        if 'student' in self.tokens:
            self.run_test("Get Student Profile", "GET", "api/auth/me", 200, user_type='student')

    def test_subjects(self):
        """Test subjects endpoints"""
        print("\n=== SUBJECTS TESTS ===")
        
        # Get subjects (public)
        success, response = self.run_test("Get Subjects", "GET", "api/subjects", 200)
        if success and response:
            print(f"   Found {len(response)} subjects")
            return response
        return []

    def test_student_features(self, subjects):
        """Test student-specific features"""
        if 'student' not in self.tokens:
            print("\n❌ Skipping student tests - no student token")
            return

        print("\n=== STUDENT FEATURES TESTS ===")
        
        if not subjects:
            print("❌ No subjects available for testing")
            return

        subject_id = subjects[0]['id']
        print(f"   Using subject: {subjects[0]['name']} (ID: {subject_id})")

        # Test pre-assessment progress
        self.run_test(
            "Get Pre-Assessment Progress",
            "GET",
            f"api/pre-assessment/{subject_id}",
            200,
            user_type='student'
        )

        # Test practice questions
        self.run_test(
            "Get Practice Questions",
            "GET",
            f"api/practice/questions/{subject_id}",
            200,
            user_type='student'
        )

        # Test AI chatbot (this might take longer due to AI processing)
        print("   Testing AI Chatbot (may take a few seconds)...")
        success, response = self.run_test(
            "AI Chatbot Interaction",
            "POST",
            "api/chat",
            200,
            data={
                "message": "Apa itu ekosistem?",
                "subject_id": subject_id
            },
            user_type='student'
        )
        if success:
            print(f"   AI Response: {response.get('response', '')[:100]}...")

        # Test chat history
        self.run_test(
            "Get Chat History",
            "GET",
            f"api/chat/history/{subject_id}",
            200,
            user_type='student'
        )

        # Test student results
        self.run_test(
            "Get Student Results",
            "GET",
            "api/student/results",
            200,
            user_type='student'
        )

    def test_gamification_features(self):
        """Test gamification features"""
        if 'student' not in self.tokens:
            print("\n❌ Skipping gamification tests - no student token")
            return

        print("\n=== GAMIFICATION FEATURES TESTS ===")
        
        # Test gamification stats
        success, response = self.run_test(
            "Get Gamification Stats",
            "GET",
            "api/gamification/stats",
            200,
            user_type='student'
        )
        if success:
            print(f"   Student XP: {response.get('xp', 0)}, Level: {response.get('level', 1)}, Rank: {response.get('rank', 'N/A')}")

        # Test student badges
        success, response = self.run_test(
            "Get Student Badges",
            "GET",
            "api/gamification/badges",
            200,
            user_type='student'
        )
        if success:
            print(f"   Student has {len(response)} badges")

        # Test all available badges
        success, response = self.run_test(
            "Get All Available Badges",
            "GET",
            "api/gamification/all-badges",
            200,
            user_type='student'
        )
        if success:
            print(f"   Total available badges: {len(response)}")

        # Test leaderboard
        success, response = self.run_test(
            "Get Leaderboard",
            "GET",
            "api/gamification/leaderboard?limit=20",
            200,
            user_type='student'
        )
        if success:
            print(f"   Leaderboard has {len(response)} students")
            if response:
                print(f"   Top student: {response[0].get('name', 'N/A')} with {response[0].get('xp', 0)} XP")

    def test_parent_portal(self):
        """Test parent portal features"""
        if 'parent' not in self.tokens:
            print("\n❌ Skipping parent tests - no parent token")
            return

        print("\n=== PARENT PORTAL TESTS ===")
        
        # Test child progress
        success, response = self.run_test(
            "Get Child Progress",
            "GET",
            "api/parent/child-progress",
            200,
            user_type='parent'
        )
        if success:
            child_name = response.get('child', {}).get('name', 'N/A')
            assessments_count = len(response.get('assessments', []))
            badges_count = len(response.get('badges', []))
            print(f"   Child: {child_name}")
            print(f"   Assessments: {assessments_count}")
            print(f"   Badges: {badges_count}")

    def test_questions_count(self, subjects):
        """Test question count for IPA and Informatika"""
        print("\n=== QUESTIONS COUNT TESTS ===")
        
        total_questions = 0
        for subject in subjects:
            success, response = self.run_test(
                f"Get Questions for {subject['name']}",
                "GET",
                f"api/questions/{subject['id']}",
                200
            )
            if success:
                count = len(response)
                total_questions += count
                print(f"   {subject['name']}: {count} questions")
        
        print(f"   Total questions: {total_questions}")
        if total_questions >= 30:
            print("   ✅ Question bank has sufficient questions (30+)")
        else:
            print(f"   ❌ Question bank has insufficient questions ({total_questions}/30)")

    def test_chatbot_restrictions(self, subjects):
        """Test AI chatbot learning-only restrictions"""
        if 'student' not in self.tokens:
            print("\n❌ Skipping chatbot restriction tests - no student token")
            return

        print("\n=== CHATBOT RESTRICTION TESTS ===")
        
        if not subjects:
            print("❌ No subjects available for testing")
            return

        subject_id = subjects[0]['id']
        
        # Test learning question (should work)
        print("   Testing learning question...")
        success, response = self.run_test(
            "AI Chatbot - Learning Question",
            "POST",
            "api/chat",
            200,
            data={
                "message": "Jelaskan tentang fotosintesis pada tumbuhan",
                "subject_id": subject_id
            },
            user_type='student'
        )
        if success:
            ai_response = response.get('response', '')
            print(f"   Learning response: {ai_response[:100]}...")
        
        # Test non-learning question (should be restricted)
        print("   Testing non-learning question...")
        success, response = self.run_test(
            "AI Chatbot - Non-Learning Question",
            "POST",
            "api/chat",
            200,
            data={
                "message": "Siapa artis favorit kamu?",
                "subject_id": subject_id
            },
            user_type='student'
        )
        if success:
            ai_response = response.get('response', '')
            print(f"   Non-learning response: {ai_response[:100]}...")
            if "Pak Nandar" in ai_response and "pembelajaran" in ai_response.lower():
                print("   ✅ Chatbot correctly restricted non-learning question")
            else:
                print("   ❌ Chatbot did not restrict non-learning question properly")

    def test_teacher_features(self, subjects):
        """Test teacher-specific features"""
        if 'teacher' not in self.tokens:
            print("\n❌ Skipping teacher tests - no teacher token")
            return

        print("\n=== TEACHER FEATURES TESTS ===")
        
        if not subjects:
            print("❌ No subjects available for testing")
            return

        subject_id = subjects[0]['id']

        # Test teacher analytics
        self.run_test(
            "Get Teacher Analytics",
            "GET",
            f"api/teacher/analytics/{subject_id}",
            200,
            user_type='teacher'
        )

        # Test readiness status
        self.run_test(
            "Get Readiness Status",
            "GET",
            f"api/teacher/readiness/{subject_id}",
            200,
            user_type='teacher'
        )

        # Test integrity logs
        self.run_test(
            "Get Integrity Logs",
            "GET",
            "api/teacher/integrity-logs",
            200,
            user_type='teacher'
        )

        # Test student analysis
        self.run_test(
            "Get Student Analysis",
            "GET",
            "api/teacher/student-analysis",
            200,
            user_type='teacher'
        )

        # Test adding learning material
        success, response = self.run_test(
            "Add Learning Material",
            "POST",
            "api/materials",
            200,
            data={
                "subject_id": subject_id,
                "title": "Test Material",
                "content": "This is a test learning material",
                "topic": "Testing",
                "material_type": "literacy"
            },
            user_type='teacher'
        )

        # Test adding question
        self.run_test(
            "Add Question",
            "POST",
            "api/questions",
            200,
            data={
                "subject_id": subject_id,
                "topic": "Testing",
                "question_text": "What is testing?",
                "options": ["A process", "A method", "A technique", "All of the above"],
                "correct_answer": 3,
                "explanation": "Testing encompasses all these aspects",
                "difficulty": "easy",
                "question_type": "literacy"
            },
            user_type='teacher'
        )

    def test_admin_features(self):
        """Test admin-specific features"""
        if 'admin' not in self.tokens:
            print("\n❌ Skipping admin tests - no admin token")
            return

        print("\n=== ADMIN FEATURES TESTS ===")

        # Test admin stats
        self.run_test(
            "Get Admin Stats",
            "GET",
            "api/admin/stats",
            200,
            user_type='admin'
        )

        # Test get all users
        self.run_test(
            "Get All Users",
            "GET",
            "api/admin/users",
            200,
            user_type='admin'
        )

    def test_access_control(self):
        """Test access control and permissions"""
        print("\n=== ACCESS CONTROL TESTS ===")

        # Test student trying to access admin endpoint
        if 'student' in self.tokens:
            self.run_test(
                "Student Access Admin (Should Fail)",
                "GET",
                "api/admin/stats",
                403,
                user_type='student'
            )

        # Test unauthenticated access to protected endpoint
        self.run_test(
            "Unauthenticated Access (Should Fail)",
            "GET",
            "api/auth/me",
            401
        )

def main():
    print("🚀 Starting LitNum AI Backend API Tests")
    print("=" * 50)
    
    tester = LitNumAPITester()
    
    # Run all tests
    tester.test_health_check()
    tester.test_database_seeding()
    tester.test_authentication()
    
    subjects = tester.test_subjects()
    
    tester.test_student_features(subjects)
    tester.test_gamification_features()
    tester.test_parent_portal()
    tester.test_questions_count(subjects)
    tester.test_chatbot_restrictions(subjects)
    tester.test_teacher_features(subjects)
    tester.test_admin_features()
    tester.test_access_control()
    
    # Print final results
    print("\n" + "=" * 50)
    print(f"📊 FINAL RESULTS")
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed / max(tester.tests_run, 1)) * 100:.1f}%")
    
    if tester.failed_tests:
        print(f"\n❌ Failed Tests:")
        for failure in tester.failed_tests:
            print(f"   - {failure}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())