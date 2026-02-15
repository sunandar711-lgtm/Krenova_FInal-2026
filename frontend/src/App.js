import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Toaster } from "./components/ui/sonner";
import { AuthProvider, useAuth } from "./contexts/AuthContext";
import LoginPage from "./pages/LoginPage";
import StudentDashboard from "./pages/student/StudentDashboard";
import ChatbotPage from "./pages/student/ChatbotPage";
import PracticePage from "./pages/student/PracticePage";
import AssessmentPage from "./pages/student/AssessmentPage";
import StudentResultsPage from "./pages/student/StudentResultsPage";
import GamificationPage from "./pages/student/GamificationPage";
import TeacherDashboard from "./pages/teacher/TeacherDashboard";
import TeacherContentPage from "./pages/teacher/TeacherContentPage";
import AdminDashboard from "./pages/admin/AdminDashboard";
import ParentDashboard from "./pages/parent/ParentDashboard";
import "./App.css";

// Protected Route Component
const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="animate-pulse text-indigo-600">Memuat...</div>
      </div>
    );
  }
  
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    // Redirect to appropriate dashboard based on role
    if (user.role === "student") return <Navigate to="/student" replace />;
    if (user.role === "teacher") return <Navigate to="/teacher" replace />;
    if (user.role === "admin") return <Navigate to="/admin" replace />;
    return <Navigate to="/login" replace />;
  }
  
  return children;
};

// Home redirect based on role
const HomeRedirect = () => {
  const { user, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="animate-pulse text-indigo-600">Memuat...</div>
      </div>
    );
  }
  
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  
  if (user.role === "student") return <Navigate to="/student" replace />;
  if (user.role === "teacher") return <Navigate to="/teacher" replace />;
  if (user.role === "admin") return <Navigate to="/admin" replace />;
  if (user.role === "parent") return <Navigate to="/parent" replace />;
  
  return <Navigate to="/login" replace />;
};

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public Routes */}
          <Route path="/login" element={<LoginPage />} />
          
          {/* Home redirect */}
          <Route path="/" element={<HomeRedirect />} />
          
          {/* Student Routes */}
          <Route
            path="/student"
            element={
              <ProtectedRoute allowedRoles={["student"]}>
                <StudentDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/student/chatbot/:subjectId"
            element={
              <ProtectedRoute allowedRoles={["student"]}>
                <ChatbotPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/student/practice/:subjectId"
            element={
              <ProtectedRoute allowedRoles={["student"]}>
                <PracticePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/student/assessment/:subjectId"
            element={
              <ProtectedRoute allowedRoles={["student"]}>
                <AssessmentPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/student/results"
            element={
              <ProtectedRoute allowedRoles={["student"]}>
                <StudentResultsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/student/gamification"
            element={
              <ProtectedRoute allowedRoles={["student"]}>
                <GamificationPage />
              </ProtectedRoute>
            }
          />
          
          {/* Parent Routes */}
          <Route
            path="/parent"
            element={
              <ProtectedRoute allowedRoles={["parent"]}>
                <ParentDashboard />
              </ProtectedRoute>
            }
          />
          
          {/* Teacher Routes */}
          <Route
            path="/teacher"
            element={
              <ProtectedRoute allowedRoles={["teacher"]}>
                <TeacherDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/teacher/content"
            element={
              <ProtectedRoute allowedRoles={["teacher"]}>
                <TeacherContentPage />
              </ProtectedRoute>
            }
          />
          
          {/* Admin Routes */}
          <Route
            path="/admin"
            element={
              <ProtectedRoute allowedRoles={["admin"]}>
                <AdminDashboard />
              </ProtectedRoute>
            }
          />
          
          {/* Catch all - redirect to home */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
        <Toaster position="top-right" richColors />
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
