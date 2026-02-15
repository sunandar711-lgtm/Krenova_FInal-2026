import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import Layout from '../../components/Layout';
import { useAuth } from '../../contexts/AuthContext';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Progress } from '../../components/ui/progress';
import { Badge } from '../../components/ui/badge';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  BookOpen, 
  MessageSquare, 
  ClipboardList, 
  CheckCircle2, 
  Lock, 
  ArrowRight,
  Sparkles,
  Trophy,
  Target,
  Loader2
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const StudentDashboard = () => {
  const { user } = useAuth();
  const [subjects, setSubjects] = useState([]);
  const [progress, setProgress] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      
      // Fetch subjects
      const subjectsRes = await axios.get(`${API_URL}/api/subjects`);
      setSubjects(subjectsRes.data);
      
      // Fetch progress for each subject
      const progressData = {};
      for (const subject of subjectsRes.data) {
        try {
          const progRes = await axios.get(`${API_URL}/api/pre-assessment/${subject.id}`);
          progressData[subject.id] = progRes.data;
        } catch (error) {
          progressData[subject.id] = {
            chat_interactions: 0,
            practice_completed: 0,
            practice_correct: 0,
            readiness_score: 0,
            is_ready: false
          };
        }
      }
      setProgress(progressData);
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Gagal memuat data');
    } finally {
      setLoading(false);
    }
  };

  const getSubjectIcon = (code) => {
    switch (code) {
      case 'IPA':
        return <div className="w-12 h-12 rounded-xl bg-emerald-100 flex items-center justify-center"><Sparkles className="w-6 h-6 text-emerald-600" /></div>;
      case 'INF':
        return <div className="w-12 h-12 rounded-xl bg-indigo-100 flex items-center justify-center"><BookOpen className="w-6 h-6 text-indigo-600" /></div>;
      default:
        return <div className="w-12 h-12 rounded-xl bg-slate-100 flex items-center justify-center"><BookOpen className="w-6 h-6 text-slate-600" /></div>;
    }
  };

  if (loading) {
    return (
      <Layout>
        <div className="container-app py-8">
          <div className="flex items-center justify-center min-h-[400px]">
            <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="container-app py-6 sm:py-8" data-testid="student-dashboard">
        {/* Welcome Section */}
        <div className="mb-8 animate-fade-in">
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 mb-2">
            Selamat datang, {user?.name}! 👋
          </h1>
          <p className="text-slate-600">
            Pilih mata pelajaran untuk memulai pembelajaran dengan AI
          </p>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center">
                  <MessageSquare className="w-5 h-5 text-indigo-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">
                    {Object.values(progress).reduce((sum, p) => sum + (p.chat_interactions || 0), 0)}
                  </p>
                  <p className="text-xs text-slate-500">Interaksi AI</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-emerald-100 flex items-center justify-center">
                  <Target className="w-5 h-5 text-emerald-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">
                    {Object.values(progress).reduce((sum, p) => sum + (p.practice_completed || 0), 0)}
                  </p>
                  <p className="text-xs text-slate-500">Latihan Selesai</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-amber-100 flex items-center justify-center">
                  <Trophy className="w-5 h-5 text-amber-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">
                    {Object.values(progress).filter(p => p.is_ready).length}
                  </p>
                  <p className="text-xs text-slate-500">Siap Asesmen</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center">
                  <CheckCircle2 className="w-5 h-5 text-purple-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">
                    {Math.round(
                      Object.values(progress).reduce((sum, p) => sum + (p.readiness_score || 0), 0) / 
                      Math.max(Object.values(progress).length, 1)
                    )}%
                  </p>
                  <p className="text-xs text-slate-500">Rata-rata Kesiapan</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Subject Cards */}
        <h2 className="text-xl font-semibold text-slate-900 mb-4">Mata Pelajaran</h2>
        <div className="grid md:grid-cols-2 gap-6">
          {subjects.map((subject, index) => {
            const subjectProgress = progress[subject.id] || {};
            const readinessScore = subjectProgress.readiness_score || 0;
            const isReady = subjectProgress.is_ready || false;
            
            return (
              <Card 
                key={subject.id} 
                className="card-base overflow-hidden animate-fade-in"
                style={{ animationDelay: `${index * 0.1}s` }}
                data-testid={`subject-card-${subject.code.toLowerCase()}`}
              >
                <CardHeader className="pb-4">
                  <div className="flex items-start justify-between">
                    {getSubjectIcon(subject.code)}
                    {isReady ? (
                      <Badge className="bg-emerald-100 text-emerald-700 hover:bg-emerald-100">
                        <CheckCircle2 className="w-3 h-3 mr-1" />
                        Siap Asesmen
                      </Badge>
                    ) : (
                      <Badge variant="outline" className="text-amber-600 border-amber-200">
                        <Lock className="w-3 h-3 mr-1" />
                        Belum Siap
                      </Badge>
                    )}
                  </div>
                  <CardTitle className="text-xl mt-4">{subject.name}</CardTitle>
                  <CardDescription>{subject.description}</CardDescription>
                </CardHeader>
                
                <CardContent className="space-y-4">
                  {/* Progress */}
                  <div>
                    <div className="flex justify-between text-sm mb-2">
                      <span className="text-slate-600">Kesiapan</span>
                      <span className="font-medium text-slate-900">{Math.round(readinessScore)}%</span>
                    </div>
                    <Progress 
                      value={readinessScore} 
                      className="h-2"
                    />
                  </div>
                  
                  {/* Stats */}
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div className="p-3 bg-slate-50 rounded-lg">
                      <p className="text-slate-500">Interaksi Chatbot</p>
                      <p className="font-semibold text-slate-900">{subjectProgress.chat_interactions || 0}x</p>
                    </div>
                    <div className="p-3 bg-slate-50 rounded-lg">
                      <p className="text-slate-500">Latihan Benar</p>
                      <p className="font-semibold text-slate-900">
                        {subjectProgress.practice_correct || 0}/{subjectProgress.practice_completed || 0}
                      </p>
                    </div>
                  </div>
                  
                  {/* Action Buttons */}
                  <div className="grid grid-cols-3 gap-2 pt-2">
                    <Link to={`/student/chatbot/${subject.id}`}>
                      <Button 
                        variant="outline" 
                        className="w-full h-auto py-3 flex flex-col items-center gap-1"
                        data-testid={`chatbot-btn-${subject.code.toLowerCase()}`}
                      >
                        <MessageSquare className="w-5 h-5 text-indigo-600" />
                        <span className="text-xs">Chatbot</span>
                      </Button>
                    </Link>
                    <Link to={`/student/practice/${subject.id}`}>
                      <Button 
                        variant="outline" 
                        className="w-full h-auto py-3 flex flex-col items-center gap-1"
                        data-testid={`practice-btn-${subject.code.toLowerCase()}`}
                      >
                        <Target className="w-5 h-5 text-emerald-600" />
                        <span className="text-xs">Latihan</span>
                      </Button>
                    </Link>
                    <Link to={`/student/assessment/${subject.id}`}>
                      <Button 
                        variant={isReady ? "default" : "outline"}
                        className={`w-full h-auto py-3 flex flex-col items-center gap-1 ${
                          isReady ? 'bg-indigo-600 hover:bg-indigo-700 text-white' : ''
                        }`}
                        disabled={!isReady}
                        data-testid={`assessment-btn-${subject.code.toLowerCase()}`}
                      >
                        {isReady ? (
                          <ClipboardList className="w-5 h-5" />
                        ) : (
                          <Lock className="w-5 h-5 text-slate-400" />
                        )}
                        <span className="text-xs">Asesmen</span>
                      </Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>

        {/* Info Card */}
        <Card className="mt-8 bg-gradient-to-br from-indigo-50 to-white border-indigo-100">
          <CardContent className="p-6">
            <div className="flex flex-col sm:flex-row items-start sm:items-center gap-4">
              <div className="w-12 h-12 rounded-full bg-indigo-100 flex items-center justify-center flex-shrink-0">
                <Sparkles className="w-6 h-6 text-indigo-600" />
              </div>
              <div className="flex-1">
                <h3 className="font-semibold text-slate-900 mb-1">
                  Cara Membuka Asesmen Utama
                </h3>
                <p className="text-sm text-slate-600">
                  Untuk mengakses asesmen utama, Anda harus: (1) Berinteraksi dengan chatbot AI minimal 3 kali, 
                  (2) Menyelesaikan minimal 3 latihan soal, dan (3) Mencapai skor kesiapan minimal 70%.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </Layout>
  );
};

export default StudentDashboard;
