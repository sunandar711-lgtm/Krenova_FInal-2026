"""
Test ANBK (Asesmen Nasional Berbasis Komputer) Format Implementation
Tests for stimulus groups, question navigation, and ANBK-specific features
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestANBKFormat:
    """Test ANBK format implementation for practice and assessment"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test data and authentication"""
        # Login as student
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "siswa1@smpn1balikpapan.sch.id",
            "password": "siswa123"
        })
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        self.token = login_response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
        self.student_id = login_response.json()["user"]["id"]
    
    def test_practice_questions_returns_anbk_format(self):
        """Test that practice questions endpoint returns ANBK format with stimulus_groups"""
        response = requests.get(
            f"{BASE_URL}/api/practice/questions/subject-ipa",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify ANBK format structure
        assert "format" in data, "Response should include format field"
        assert data["format"] == "anbk", "Format should be 'anbk'"
        
        assert "stimulus_groups" in data, "Response should include stimulus_groups"
        assert "questions" in data, "Response should include questions for backward compatibility"
        
        # Verify stimulus_groups structure
        stimulus_groups = data["stimulus_groups"]
        assert len(stimulus_groups) > 0, "Should have at least one stimulus group"
        
        for group in stimulus_groups:
            assert "stimulus_id" in group, "Each group should have stimulus_id"
            assert "stimulus" in group, "Each group should have stimulus content"
            assert "stimulus_type" in group, "Each group should have stimulus_type"
            assert "questions" in group, "Each group should have questions array"
            assert len(group["questions"]) > 0, "Each group should have at least one question"
    
    def test_stimulus_content_structure(self):
        """Test that stimulus content is properly structured"""
        response = requests.get(
            f"{BASE_URL}/api/practice/questions/subject-ipa",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        
        stimulus_groups = data["stimulus_groups"]
        first_group = stimulus_groups[0]
        
        # Verify stimulus content
        assert first_group["stimulus"], "Stimulus should not be empty"
        assert len(first_group["stimulus"]) > 50, "Stimulus should have substantial content"
        
        # Verify stimulus_type is valid
        valid_types = ["text", "table", "flowchart", "image", "data"]
        assert first_group["stimulus_type"] in valid_types, f"Invalid stimulus_type: {first_group['stimulus_type']}"
    
    def test_questions_have_stimulus_reference(self):
        """Test that questions reference their parent stimulus"""
        response = requests.get(
            f"{BASE_URL}/api/practice/questions/subject-ipa",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        
        for group in data["stimulus_groups"]:
            for question in group["questions"]:
                assert question.get("stimulus_id") == group["stimulus_id"], \
                    "Question stimulus_id should match group stimulus_id"
    
    def test_practice_submit_answer_flow(self):
        """Test submitting answer for practice question"""
        # Get practice questions
        response = requests.get(
            f"{BASE_URL}/api/practice/questions/subject-ipa",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Get first question
        first_question = data["questions"][0]
        question_id = first_question["id"]
        
        # Submit answer
        submit_response = requests.post(
            f"{BASE_URL}/api/practice/submit",
            headers=self.headers,
            json={
                "question_id": question_id,
                "answer": 0  # First option
            }
        )
        assert submit_response.status_code == 200
        result = submit_response.json()
        
        # Verify response structure
        assert "correct" in result, "Response should include correct field"
        assert "correct_answer" in result, "Response should include correct_answer"
        assert "explanation" in result, "Response should include explanation"
        assert "xp_gained" in result, "Response should include xp_gained"
    
    def test_informatika_subject_anbk_format(self):
        """Test ANBK format for Informatika subject"""
        response = requests.get(
            f"{BASE_URL}/api/practice/questions/subject-informatika",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["format"] == "anbk"
        assert len(data["stimulus_groups"]) > 0
        
        # Verify Informatika-specific content
        for group in data["stimulus_groups"]:
            assert group["stimulus"], "Informatika stimulus should not be empty"


class TestStudentDashboard:
    """Test student dashboard and navigation"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test data and authentication"""
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "siswa1@smpn1balikpapan.sch.id",
            "password": "siswa123"
        })
        assert login_response.status_code == 200
        self.token = login_response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_subjects_endpoint(self):
        """Test subjects endpoint returns IPA and Informatika"""
        response = requests.get(f"{BASE_URL}/api/subjects")
        assert response.status_code == 200
        subjects = response.json()
        
        assert len(subjects) >= 2, "Should have at least 2 subjects"
        subject_codes = [s["code"] for s in subjects]
        assert "IPA" in subject_codes, "Should have IPA subject"
        assert "INF" in subject_codes, "Should have Informatika subject"
    
    def test_pre_assessment_progress(self):
        """Test pre-assessment progress endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/pre-assessment/subject-ipa",
            headers=self.headers
        )
        assert response.status_code == 200
        progress = response.json()
        
        assert "chat_interactions" in progress
        assert "practice_completed" in progress
        assert "practice_correct" in progress
        assert "readiness_score" in progress
        assert "is_ready" in progress


class TestGamification:
    """Test gamification features"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test data and authentication"""
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "siswa1@smpn1balikpapan.sch.id",
            "password": "siswa123"
        })
        assert login_response.status_code == 200
        self.token = login_response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_badges_endpoint(self):
        """Test badges endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/gamification/badges",
            headers=self.headers
        )
        assert response.status_code == 200
        badges = response.json()
        assert isinstance(badges, list)
    
    def test_all_badges_endpoint(self):
        """Test all available badges endpoint"""
        response = requests.get(f"{BASE_URL}/api/gamification/all-badges")
        assert response.status_code == 200
        badges = response.json()
        
        assert len(badges) > 0, "Should have available badges"
        for badge in badges:
            assert "badge_id" in badge
            assert "name" in badge
            assert "description" in badge
            assert "xp" in badge
            assert "icon" in badge
    
    def test_leaderboard_endpoint(self):
        """Test leaderboard endpoint"""
        response = requests.get(f"{BASE_URL}/api/gamification/leaderboard")
        assert response.status_code == 200
        leaderboard = response.json()
        
        assert isinstance(leaderboard, list)
        if len(leaderboard) > 0:
            first_entry = leaderboard[0]
            assert "rank" in first_entry
            assert "name" in first_entry
            assert "xp" in first_entry
            assert "level" in first_entry
    
    def test_gamification_stats(self):
        """Test gamification stats endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/gamification/stats",
            headers=self.headers
        )
        assert response.status_code == 200
        stats = response.json()
        
        assert "xp" in stats
        assert "level" in stats
        assert "badges_count" in stats
        assert "rank" in stats


class TestAuthentication:
    """Test authentication flows"""
    
    def test_student_login(self):
        """Test student login"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "siswa1@smpn1balikpapan.sch.id",
            "password": "siswa123"
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "access_token" in data
        assert data["user"]["role"] == "student"
        assert data["user"]["name"] == "Ahmad Fauzi"
    
    def test_teacher_login(self):
        """Test teacher login"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "guru.ipa@smpn1balikpapan.sch.id",
            "password": "guru123"
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "access_token" in data
        assert data["user"]["role"] == "teacher"
    
    def test_parent_login(self):
        """Test parent login"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "orangtua1@gmail.com",
            "password": "parent123"
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "access_token" in data
        assert data["user"]["role"] == "parent"
    
    def test_invalid_login(self):
        """Test invalid login credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "invalid@test.com",
            "password": "wrongpassword"
        })
        assert response.status_code == 401


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
