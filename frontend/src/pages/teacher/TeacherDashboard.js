import { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import { useAuth } from '../../contexts/AuthContext';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Progress } from '../../components/ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../../components/ui/table';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend
} from 'recharts';
import { 
  Users, 
  Target, 
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
  BookOpen,
  Loader2,
  RefreshCw
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const COLORS = ['#EF4444', '#F59E0B', '#10B981'];
const PIE_COLORS = ['#4F46E5', '#10B981', '#F59E0B'];

const TeacherDashboard = () => {
  const { user } = useAuth();
  const [subjects, setSubjects] = useState([]);
  const [selectedSubject, setSelectedSubject] = useState('');
  const [analytics, setAnalytics] = useState(null);
  const [readiness, setReadiness] = useState([]);
  const [integrityLogs, setIntegrityLogs] = useState([]);
  const [studentAnalysis, setStudentAnalysis] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSubjects();
  }, []);

  useEffect(() => {
    if (selectedSubject) {
      fetchDashboardData();
    }
  }, [selectedSubject]);

  const fetchSubjects = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/subjects`);
      setSubjects(response.data);
      if (response.data.length > 0) {
        // Select teacher's subject if available
        const teacherSubject = response.data.find(s => s.name === user?.subject);
        setSelectedSubject(teacherSubject?.id || response.data[0].id);
      }
    } catch (error) {
      console.error('Error fetching subjects:', error);
      toast.error('Gagal memuat mata pelajaran');
    }
  };

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      
      const [analyticsRes, readinessRes, integrityRes, analysisRes] = await Promise.all([
        axios.get(`${API_URL}/api/teacher/analytics/${selectedSubject}`),
        axios.get(`${API_URL}/api/teacher/readiness/${selectedSubject}`),
        axios.get(`${API_URL}/api/teacher/integrity-logs`),
        axios.get(`${API_URL}/api/teacher/student-analysis`)
      ]);
      
      setAnalytics(analyticsRes.data);
      setReadiness(readinessRes.data);
      setIntegrityLogs(integrityRes.data.filter(l => l.subject_id === selectedSubject));
      setStudentAnalysis(analysisRes.data.filter(a => a.subject_id === selectedSubject));
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast.error('Gagal memuat data dashboard');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('id-ID', {
      day: 'numeric',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const classificationData = analytics ? [
    { name: 'Rendah', value: analytics.classifications.Low, color: '#EF4444' },
    { name: 'Sedang', value: analytics.classifications.Medium, color: '#F59E0B' },
    { name: 'Tinggi', value: analytics.classifications.High, color: '#10B981' }
  ] : [];

  const recommendationData = analytics ? [
    { name: 'Remedial', value: analytics.recommendations.Remedial },
    { name: 'Penguatan', value: analytics.recommendations.Reinforcement },
    { name: 'Pengayaan', value: analytics.recommendations.Enrichment }
  ] : [];

  if (loading && !analytics) {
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
      <div className="container-app py-6 sm:py-8" data-testid="teacher-dashboard">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Dashboard Guru</h1>
            <p className="text-slate-600">Monitor perkembangan dan hasil siswa</p>
          </div>
          <div className="flex items-center gap-3">
            <Select value={selectedSubject} onValueChange={setSelectedSubject}>
              <SelectTrigger className="w-[200px]" data-testid="subject-select">
                <SelectValue placeholder="Pilih mata pelajaran" />
              </SelectTrigger>
              <SelectContent>
                {subjects.map(subject => (
                  <SelectItem key={subject.id} value={subject.id}>
                    {subject.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Button variant="outline" size="icon" onClick={fetchDashboardData} data-testid="refresh-button">
              <RefreshCw className="w-4 h-4" />
            </Button>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center">
                  <Users className="w-5 h-5 text-indigo-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">{analytics?.total_students || 0}</p>
                  <p className="text-xs text-slate-500">Total Siswa</p>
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
                  <p className="text-2xl font-bold text-slate-900">{analytics?.total_assessments || 0}</p>
                  <p className="text-xs text-slate-500">Asesmen Selesai</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-amber-100 flex items-center justify-center">
                  <TrendingUp className="w-5 h-5 text-amber-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">{analytics?.average_score || 0}%</p>
                  <p className="text-xs text-slate-500">Rata-rata Skor</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-red-100 flex items-center justify-center">
                  <AlertTriangle className="w-5 h-5 text-red-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">{analytics?.integrity_issues || 0}</p>
                  <p className="text-xs text-slate-500">Pelanggaran</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Charts */}
        <div className="grid lg:grid-cols-2 gap-6 mb-6">
          {/* Classification Chart */}
          <Card className="card-base">
            <CardHeader>
              <CardTitle className="text-lg">Distribusi Klasifikasi Siswa</CardTitle>
              <CardDescription>Berdasarkan hasil asesmen</CardDescription>
            </CardHeader>
            <CardContent>
              {classificationData.some(d => d.value > 0) ? (
                <ResponsiveContainer width="100%" height={250}>
                  <PieChart>
                    <Pie
                      data={classificationData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {classificationData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div className="h-[250px] flex items-center justify-center text-slate-500">
                  Belum ada data
                </div>
              )}
            </CardContent>
          </Card>

          {/* Scores Chart */}
          <Card className="card-base">
            <CardHeader>
              <CardTitle className="text-lg">Rata-rata Skor</CardTitle>
              <CardDescription>Perbandingan Literasi vs Numerasi</CardDescription>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={[
                  { name: 'Literasi', value: analytics?.average_literacy || 0 },
                  { name: 'Numerasi', value: analytics?.average_numeracy || 0 }
                ]}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#4F46E5" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </div>

        {/* Tabs */}
        <Tabs defaultValue="readiness" className="space-y-4">
          <TabsList>
            <TabsTrigger value="readiness" data-testid="tab-readiness">Kesiapan Siswa</TabsTrigger>
            <TabsTrigger value="results" data-testid="tab-results">Hasil Analisis</TabsTrigger>
            <TabsTrigger value="integrity" data-testid="tab-integrity">Log Integritas</TabsTrigger>
          </TabsList>

          {/* Readiness Tab */}
          <TabsContent value="readiness">
            <Card className="card-base">
              <CardHeader>
                <CardTitle className="text-lg">Status Kesiapan Pra-Asesmen</CardTitle>
                <CardDescription>
                  Siswa harus menyelesaikan pra-asesmen sebelum mengakses asesmen utama
                </CardDescription>
              </CardHeader>
              <CardContent>
                {readiness.length === 0 ? (
                  <p className="text-center text-slate-500 py-8">Belum ada data kesiapan siswa</p>
                ) : (
                  <div className="overflow-x-auto">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Siswa</TableHead>
                          <TableHead className="text-center">Chat AI</TableHead>
                          <TableHead className="text-center">Latihan</TableHead>
                          <TableHead className="text-center">Kesiapan</TableHead>
                          <TableHead className="text-center">Status</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {readiness.map((item, index) => (
                          <TableRow key={index}>
                            <TableCell>
                              <div>
                                <p className="font-medium">{item.student_name || 'Unknown'}</p>
                                <p className="text-xs text-slate-500">{item.student_email}</p>
                              </div>
                            </TableCell>
                            <TableCell className="text-center">
                              <Badge variant={item.chat_interactions >= 3 ? "default" : "outline"} className={
                                item.chat_interactions >= 3 ? "bg-emerald-100 text-emerald-700" : ""
                              }>
                                {item.chat_interactions}/3
                              </Badge>
                            </TableCell>
                            <TableCell className="text-center">
                              <Badge variant={item.practice_completed >= 3 ? "default" : "outline"} className={
                                item.practice_completed >= 3 ? "bg-emerald-100 text-emerald-700" : ""
                              }>
                                {item.practice_correct || 0}/{item.practice_completed || 0}
                              </Badge>
                            </TableCell>
                            <TableCell>
                              <div className="w-24 mx-auto">
                                <div className="flex justify-between text-xs mb-1">
                                  <span>{Math.round(item.readiness_score || 0)}%</span>
                                </div>
                                <Progress value={item.readiness_score || 0} className="h-2" />
                              </div>
                            </TableCell>
                            <TableCell className="text-center">
                              {item.is_ready ? (
                                <Badge className="bg-emerald-100 text-emerald-700">
                                  <CheckCircle2 className="w-3 h-3 mr-1" />
                                  Siap
                                </Badge>
                              ) : (
                                <Badge variant="outline" className="text-amber-600 border-amber-200">
                                  Belum Siap
                                </Badge>
                              )}
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Results Tab */}
          <TabsContent value="results">
            <Card className="card-base">
              <CardHeader>
                <CardTitle className="text-lg">Analisis Hasil Siswa</CardTitle>
                <CardDescription>
                  Klasifikasi dan rekomendasi berdasarkan AI
                </CardDescription>
              </CardHeader>
              <CardContent>
                {studentAnalysis.length === 0 ? (
                  <p className="text-center text-slate-500 py-8">Belum ada hasil analisis</p>
                ) : (
                  <div className="overflow-x-auto">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Siswa</TableHead>
                          <TableHead className="text-center">Skor</TableHead>
                          <TableHead className="text-center">Literasi</TableHead>
                          <TableHead className="text-center">Numerasi</TableHead>
                          <TableHead className="text-center">Klasifikasi</TableHead>
                          <TableHead className="text-center">Rekomendasi</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {studentAnalysis.map((item, index) => (
                          <TableRow key={index}>
                            <TableCell className="font-medium">{item.student_name}</TableCell>
                            <TableCell className="text-center font-bold">
                              {Math.round(item.overall_score || 0)}%
                            </TableCell>
                            <TableCell className="text-center">
                              {Math.round(item.literacy_score || 0)}%
                            </TableCell>
                            <TableCell className="text-center">
                              {Math.round(item.numeracy_score || 0)}%
                            </TableCell>
                            <TableCell className="text-center">
                              <Badge className={
                                item.classification === 'High' ? 'bg-emerald-100 text-emerald-700' :
                                item.classification === 'Medium' ? 'bg-amber-100 text-amber-700' :
                                'bg-red-100 text-red-700'
                              }>
                                {item.classification === 'High' ? 'Tinggi' :
                                 item.classification === 'Medium' ? 'Sedang' : 'Rendah'}
                              </Badge>
                            </TableCell>
                            <TableCell className="text-center">
                              <Badge variant="outline" className="border-indigo-200 text-indigo-700">
                                {item.recommendation === 'Enrichment' ? 'Pengayaan' :
                                 item.recommendation === 'Reinforcement' ? 'Penguatan' : 'Remedial'}
                              </Badge>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Integrity Tab */}
          <TabsContent value="integrity">
            <Card className="card-base">
              <CardHeader>
                <CardTitle className="text-lg flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-amber-600" />
                  Log Pelanggaran Integritas
                </CardTitle>
                <CardDescription>
                  Catatan perpindahan tab/aplikasi saat asesmen berlangsung
                </CardDescription>
              </CardHeader>
              <CardContent>
                {integrityLogs.length === 0 ? (
                  <p className="text-center text-slate-500 py-8">
                    Tidak ada pelanggaran tercatat
                  </p>
                ) : (
                  <div className="overflow-x-auto">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Siswa</TableHead>
                          <TableHead>Jenis Pelanggaran</TableHead>
                          <TableHead>Waktu</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {integrityLogs.map((log, index) => (
                          <TableRow key={index}>
                            <TableCell className="font-medium">{log.student_name}</TableCell>
                            <TableCell>
                              <Badge variant="outline" className="text-red-600 border-red-200">
                                {log.violation_type === 'tab_switch' ? 'Perpindahan Tab' : log.violation_type}
                              </Badge>
                            </TableCell>
                            <TableCell className="text-slate-600">
                              {formatDate(log.timestamp)}
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </Layout>
  );
};

export default TeacherDashboard;
