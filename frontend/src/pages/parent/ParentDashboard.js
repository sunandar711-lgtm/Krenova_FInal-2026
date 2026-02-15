import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Progress } from '../../components/ui/progress';
import { Badge } from '../../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  User, 
  Trophy, 
  Target, 
  BookOpen,
  Calendar,
  Award,
  Download,
  LogOut,
  Link as LinkIcon,
  Loader2,
  TrendingUp
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;
const SCHOOL_LOGO = "https://customer-assets.emergentagent.com/job_litnum-ai/artifacts/sggt7hp6_Logo%20SMP%201.jfif";

const ParentDashboard = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [childData, setChildData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [linkEmail, setLinkEmail] = useState('');
  const [linking, setLinking] = useState(false);

  useEffect(() => {
    if (user?.child_id) {
      fetchChildProgress();
    } else {
      setLoading(false);
    }
  }, [user]);

  const fetchChildProgress = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_URL}/api/parent/child-progress`);
      setChildData(response.data);
    } catch (error) {
      console.error('Error fetching child progress:', error);
      if (error.response?.status === 400) {
        // No child linked yet
        setChildData(null);
      } else {
        toast.error('Gagal memuat data anak');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleLinkChild = async (e) => {
    e.preventDefault();
    if (!linkEmail) {
      toast.error('Masukkan email siswa');
      return;
    }

    setLinking(true);
    try {
      const response = await axios.post(`${API_URL}/api/parent/link-child`, {
        child_email: linkEmail
      });
      toast.success(`Berhasil terhubung dengan ${response.data.child_name}`);
      window.location.reload();
    } catch (error) {
      console.error('Error linking child:', error);
      toast.error(error.response?.data?.detail || 'Gagal menghubungkan akun');
    } finally {
      setLinking(false);
    }
  };

  const handleDownloadReport = async (sessionId) => {
    try {
      const response = await axios.get(`${API_URL}/api/student/report/${sessionId}`, {
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `Laporan_Asesmen.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      
      toast.success('Laporan berhasil diunduh');
    } catch (error) {
      console.error('Error downloading report:', error);
      toast.error('Gagal mengunduh laporan');
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('id-ID', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    });
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <img src={SCHOOL_LOGO} alt="Logo" className="h-10 w-10 object-contain" />
              <div>
                <h1 className="text-lg font-bold text-slate-900">Portal Orang Tua</h1>
                <p className="text-xs text-slate-500">SMP Negeri 1 Balikpapan</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <span className="text-sm text-slate-600">{user?.name}</span>
              <Button variant="ghost" size="sm" onClick={handleLogout}>
                <LogOut className="w-4 h-4 mr-2" />
                Keluar
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 pb-20" data-testid="parent-dashboard">
        {!childData ? (
          // Link Child Form
          <Card className="max-w-md mx-auto mt-8">
            <CardHeader className="text-center">
              <div className="w-16 h-16 rounded-full bg-indigo-100 flex items-center justify-center mx-auto mb-4">
                <LinkIcon className="w-8 h-8 text-indigo-600" />
              </div>
              <CardTitle>Hubungkan dengan Akun Anak</CardTitle>
              <CardDescription>
                Masukkan email siswa untuk melihat progress pembelajaran anak Anda
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleLinkChild} className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="child-email">Email Siswa</Label>
                  <Input
                    id="child-email"
                    type="email"
                    placeholder="email.siswa@smpn1balikpapan.sch.id"
                    value={linkEmail}
                    onChange={(e) => setLinkEmail(e.target.value)}
                    data-testid="child-email-input"
                  />
                </div>
                <Button 
                  type="submit" 
                  className="w-full btn-primary"
                  disabled={linking}
                  data-testid="link-child-button"
                >
                  {linking ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                  Hubungkan
                </Button>
              </form>
            </CardContent>
          </Card>
        ) : (
          // Child Progress View
          <>
            {/* Child Info Card */}
            <Card className="mb-6 bg-gradient-to-br from-indigo-500 to-purple-600 text-white">
              <CardContent className="p-6">
                <div className="flex flex-col sm:flex-row items-center gap-6">
                  <div className="w-20 h-20 rounded-full bg-white/20 flex items-center justify-center">
                    <User className="w-10 h-10" />
                  </div>
                  <div className="flex-1 text-center sm:text-left">
                    <h2 className="text-2xl font-bold mb-1">{childData.child.name}</h2>
                    <p className="text-white/80">Level {childData.child.level} • {childData.child.xp} XP</p>
                  </div>
                  <div className="grid grid-cols-2 gap-4 text-center">
                    <div className="p-3 bg-white/10 rounded-xl">
                      <p className="text-2xl font-bold">{childData.assessments.length}</p>
                      <p className="text-sm text-white/80">Asesmen</p>
                    </div>
                    <div className="p-3 bg-white/10 rounded-xl">
                      <p className="text-2xl font-bold">{childData.badges.length}</p>
                      <p className="text-sm text-white/80">Badge</p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Tabs defaultValue="progress" className="space-y-4">
              <TabsList>
                <TabsTrigger value="progress">Progress Pembelajaran</TabsTrigger>
                <TabsTrigger value="results">Hasil Asesmen</TabsTrigger>
                <TabsTrigger value="badges">Pencapaian</TabsTrigger>
              </TabsList>

              {/* Progress Tab */}
              <TabsContent value="progress">
                <div className="grid md:grid-cols-2 gap-6">
                  {childData.subjects.map((subject) => {
                    const progress = childData.pre_assessments.find(p => p.subject_id === subject.id) || {};
                    
                    return (
                      <Card key={subject.id} className="card-base">
                        <CardHeader>
                          <CardTitle className="text-lg flex items-center gap-2">
                            <BookOpen className="w-5 h-5 text-indigo-600" />
                            {subject.name}
                          </CardTitle>
                        </CardHeader>
                        <CardContent className="space-y-4">
                          <div>
                            <div className="flex justify-between text-sm mb-2">
                              <span className="text-slate-600">Kesiapan Asesmen</span>
                              <span className="font-medium">{Math.round(progress.readiness_score || 0)}%</span>
                            </div>
                            <Progress value={progress.readiness_score || 0} className="h-2" />
                          </div>
                          
                          <div className="grid grid-cols-2 gap-3 text-sm">
                            <div className="p-3 bg-slate-50 rounded-lg">
                              <p className="text-slate-500">Interaksi AI</p>
                              <p className="font-semibold">{progress.chat_interactions || 0}x</p>
                            </div>
                            <div className="p-3 bg-slate-50 rounded-lg">
                              <p className="text-slate-500">Latihan</p>
                              <p className="font-semibold">
                                {progress.practice_correct || 0}/{progress.practice_completed || 0}
                              </p>
                            </div>
                          </div>
                          
                          <Badge className={progress.is_ready ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'}>
                            {progress.is_ready ? 'Siap Asesmen' : 'Belum Siap Asesmen'}
                          </Badge>
                        </CardContent>
                      </Card>
                    );
                  })}
                </div>
              </TabsContent>

              {/* Results Tab */}
              <TabsContent value="results">
                {childData.assessments.length === 0 ? (
                  <Card className="card-base">
                    <CardContent className="py-8 text-center">
                      <Target className="w-12 h-12 text-slate-300 mx-auto mb-4" />
                      <p className="text-slate-600">Belum ada hasil asesmen</p>
                    </CardContent>
                  </Card>
                ) : (
                  <div className="space-y-4">
                    {childData.assessments.map((assessment) => {
                      const analysis = childData.analysis.find(a => a.session_id === assessment.id);
                      const subject = childData.subjects.find(s => s.id === assessment.subject_id);
                      
                      return (
                        <Card key={assessment.id} className="card-base">
                          <CardContent className="p-4 sm:p-6">
                            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                              <div className="flex items-start gap-4">
                                <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${
                                  assessment.score >= 75 ? 'bg-emerald-100' :
                                  assessment.score >= 50 ? 'bg-amber-100' : 'bg-red-100'
                                }`}>
                                  <Trophy className={`w-6 h-6 ${
                                    assessment.score >= 75 ? 'text-emerald-600' :
                                    assessment.score >= 50 ? 'text-amber-600' : 'text-red-600'
                                  }`} />
                                </div>
                                <div>
                                  <h3 className="font-semibold text-slate-900">{subject?.name}</h3>
                                  <div className="flex items-center gap-2 text-sm text-slate-500 mt-1">
                                    <Calendar className="w-4 h-4" />
                                    {formatDate(assessment.completed_at)}
                                  </div>
                                </div>
                              </div>
                              
                              <div className="flex items-center gap-4">
                                <div className="text-right">
                                  <p className="text-2xl font-bold text-slate-900">{Math.round(assessment.score)}%</p>
                                  <p className="text-xs text-slate-500">Skor Total</p>
                                </div>
                                
                                {analysis && (
                                  <Badge className={
                                    analysis.classification === 'High' ? 'bg-emerald-100 text-emerald-700' :
                                    analysis.classification === 'Medium' ? 'bg-amber-100 text-amber-700' :
                                    'bg-red-100 text-red-700'
                                  }>
                                    {analysis.classification === 'High' ? 'Tinggi' :
                                     analysis.classification === 'Medium' ? 'Sedang' : 'Rendah'}
                                  </Badge>
                                )}
                                
                                <Button 
                                  variant="outline" 
                                  size="sm"
                                  onClick={() => handleDownloadReport(assessment.id)}
                                  data-testid={`download-report-${assessment.id}`}
                                >
                                  <Download className="w-4 h-4 mr-1" />
                                  PDF
                                </Button>
                              </div>
                            </div>
                            
                            {/* Score Details */}
                            <div className="grid sm:grid-cols-2 gap-4 mt-4 pt-4 border-t">
                              <div>
                                <div className="flex justify-between text-sm mb-1">
                                  <span className="text-slate-600">Literasi</span>
                                  <span className="font-medium">{Math.round(assessment.literacy_score || 0)}%</span>
                                </div>
                                <Progress value={assessment.literacy_score || 0} className="h-2" />
                              </div>
                              <div>
                                <div className="flex justify-between text-sm mb-1">
                                  <span className="text-slate-600">Numerasi</span>
                                  <span className="font-medium">{Math.round(assessment.numeracy_score || 0)}%</span>
                                </div>
                                <Progress value={assessment.numeracy_score || 0} className="h-2" />
                              </div>
                            </div>
                            
                            {/* Recommendation */}
                            {analysis && (
                              <div className="mt-4 p-3 bg-indigo-50 rounded-lg">
                                <p className="text-sm">
                                  <span className="font-medium text-indigo-900">Rekomendasi: </span>
                                  <span className="text-indigo-700">
                                    {analysis.recommendation === 'Enrichment' ? 'Pengayaan - Lanjutkan dengan materi lebih menantang' :
                                     analysis.recommendation === 'Reinforcement' ? 'Penguatan - Perkuat pemahaman konsep dasar' :
                                     'Remedial - Pelajari ulang materi yang belum dipahami'}
                                  </span>
                                </p>
                              </div>
                            )}
                          </CardContent>
                        </Card>
                      );
                    })}
                  </div>
                )}
              </TabsContent>

              {/* Badges Tab */}
              <TabsContent value="badges">
                {childData.badges.length === 0 ? (
                  <Card className="card-base">
                    <CardContent className="py-8 text-center">
                      <Award className="w-12 h-12 text-slate-300 mx-auto mb-4" />
                      <p className="text-slate-600">Belum ada badge yang diraih</p>
                    </CardContent>
                  </Card>
                ) : (
                  <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
                    {childData.badges.map((badge) => (
                      <Card key={badge.id} className="card-base text-center ring-2 ring-amber-400">
                        <CardContent className="p-4">
                          <div className="text-5xl mb-3">{badge.icon}</div>
                          <h3 className="font-semibold text-slate-900 mb-1">{badge.name}</h3>
                          <p className="text-xs text-slate-500 mb-2">{badge.description}</p>
                          <Badge className="bg-amber-100 text-amber-700">+{badge.xp} XP</Badge>
                          <p className="text-xs text-emerald-600 mt-2">
                            Diraih: {formatDate(badge.earned_at)}
                          </p>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                )}
              </TabsContent>
            </Tabs>
          </>
        )}
      </main>

      {/* Footer */}
      <footer className="fixed bottom-0 left-0 right-0 bg-slate-800 text-white py-3 text-center text-sm">
        <p>Design By Sunandar Ero, S.Kom</p>
      </footer>
    </div>
  );
};

export default ParentDashboard;
