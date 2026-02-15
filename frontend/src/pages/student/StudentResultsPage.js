import { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Badge } from '../../components/ui/badge';
import { Button } from '../../components/ui/button';
import { Progress } from '../../components/ui/progress';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  Trophy, 
  Target, 
  BookOpen,
  Calendar,
  TrendingUp,
  Loader2,
  Download
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const StudentResultsPage = () => {
  const [results, setResults] = useState([]);
  const [analysis, setAnalysis] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      
      const [resultsRes, analysisRes, subjectsRes] = await Promise.all([
        axios.get(`${API_URL}/api/student/results`),
        axios.get(`${API_URL}/api/student/analysis`),
        axios.get(`${API_URL}/api/subjects`)
      ]);
      
      setResults(resultsRes.data);
      setAnalysis(analysisRes.data);
      setSubjects(subjectsRes.data);
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Gagal memuat data hasil');
    } finally {
      setLoading(false);
    }
  };

  const getSubjectName = (subjectId) => {
    const subject = subjects.find(s => s.id === subjectId);
    return subject?.name || subjectId;
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('id-ID', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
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

  // Calculate stats
  const avgScore = results.length > 0 
    ? Math.round(results.reduce((sum, r) => sum + (r.score || 0), 0) / results.length)
    : 0;
  const avgLiteracy = analysis.length > 0
    ? Math.round(analysis.reduce((sum, a) => sum + (a.literacy_score || 0), 0) / analysis.length)
    : 0;
  const avgNumeracy = analysis.length > 0
    ? Math.round(analysis.reduce((sum, a) => sum + (a.numeracy_score || 0), 0) / analysis.length)
    : 0;

  return (
    <Layout>
      <div className="container-app py-6 sm:py-8" data-testid="student-results-page">
        <h1 className="text-2xl font-bold text-slate-900 mb-2">Hasil Pembelajaran Saya</h1>
        <p className="text-slate-600 mb-6">Lihat perkembangan dan hasil asesmen Anda</p>

        {/* Stats Overview */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center">
                  <Target className="w-5 h-5 text-indigo-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">{results.length}</p>
                  <p className="text-xs text-slate-500">Asesmen Selesai</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-emerald-100 flex items-center justify-center">
                  <Trophy className="w-5 h-5 text-emerald-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">{avgScore}%</p>
                  <p className="text-xs text-slate-500">Rata-rata Skor</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center">
                  <BookOpen className="w-5 h-5 text-purple-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">{avgLiteracy}%</p>
                  <p className="text-xs text-slate-500">Literasi</p>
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
                  <p className="text-2xl font-bold text-slate-900">{avgNumeracy}%</p>
                  <p className="text-xs text-slate-500">Numerasi</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Results List */}
        <h2 className="text-lg font-semibold text-slate-900 mb-4">Riwayat Asesmen</h2>
        
        {results.length === 0 ? (
          <Card className="card-base">
            <CardContent className="p-8 text-center">
              <div className="w-16 h-16 rounded-full bg-slate-100 flex items-center justify-center mx-auto mb-4">
                <Target className="w-8 h-8 text-slate-400" />
              </div>
              <p className="text-slate-600">Belum ada hasil asesmen</p>
              <p className="text-sm text-slate-500 mt-1">
                Selesaikan pra-asesmen untuk mulai mengerjakan asesmen utama
              </p>
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-4">
            {results.map((result, index) => {
              const relatedAnalysis = analysis.find(a => a.session_id === result.id);
              
              return (
                <Card key={result.id} className="card-base animate-fade-in" style={{ animationDelay: `${index * 0.1}s` }}>
                  <CardContent className="p-4 sm:p-6">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                      <div className="flex items-start gap-4">
                        <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${
                          result.score >= 75 ? 'bg-emerald-100' :
                          result.score >= 50 ? 'bg-amber-100' : 'bg-red-100'
                        }`}>
                          <Trophy className={`w-6 h-6 ${
                            result.score >= 75 ? 'text-emerald-600' :
                            result.score >= 50 ? 'text-amber-600' : 'text-red-600'
                          }`} />
                        </div>
                        <div>
                          <h3 className="font-semibold text-slate-900">
                            {getSubjectName(result.subject_id)}
                          </h3>
                          <div className="flex items-center gap-2 text-sm text-slate-500 mt-1">
                            <Calendar className="w-4 h-4" />
                            {formatDate(result.completed_at)}
                          </div>
                        </div>
                      </div>
                      
                      <div className="flex items-center gap-4">
                        {/* Score */}
                        <div className="text-right">
                          <p className="text-2xl font-bold text-slate-900">{Math.round(result.score)}%</p>
                          <p className="text-xs text-slate-500">Skor Total</p>
                        </div>
                        
                        {/* Classification Badge */}
                        {relatedAnalysis && (
                          <Badge className={
                            relatedAnalysis.classification === 'High' ? 'bg-emerald-100 text-emerald-700' :
                            relatedAnalysis.classification === 'Medium' ? 'bg-amber-100 text-amber-700' :
                            'bg-red-100 text-red-700'
                          }>
                            {relatedAnalysis.classification === 'High' ? 'Tinggi' :
                             relatedAnalysis.classification === 'Medium' ? 'Sedang' : 'Rendah'}
                          </Badge>
                        )}
                        
                        {/* Download Button */}
                        <Button 
                          variant="outline" 
                          size="sm"
                          onClick={() => handleDownloadReport(result.id)}
                          data-testid={`download-report-${result.id}`}
                        >
                          <Download className="w-4 h-4 mr-1" />
                          PDF
                        </Button>
                      </div>
                    </div>
                    
                    {/* Progress Bars */}
                    <div className="grid sm:grid-cols-2 gap-4 mt-4 pt-4 border-t">
                      <div>
                        <div className="flex justify-between text-sm mb-1">
                          <span className="text-slate-600">Literasi</span>
                          <span className="font-medium">{Math.round(result.literacy_score || relatedAnalysis?.literacy_score || 0)}%</span>
                        </div>
                        <Progress value={result.literacy_score || relatedAnalysis?.literacy_score || 0} className="h-2" />
                      </div>
                      <div>
                        <div className="flex justify-between text-sm mb-1">
                          <span className="text-slate-600">Numerasi</span>
                          <span className="font-medium">{Math.round(result.numeracy_score || relatedAnalysis?.numeracy_score || 0)}%</span>
                        </div>
                        <Progress value={result.numeracy_score || relatedAnalysis?.numeracy_score || 0} className="h-2" />
                      </div>
                    </div>
                    
                    {/* Recommendation */}
                    {relatedAnalysis && (
                      <div className="mt-4 p-3 bg-indigo-50 rounded-lg">
                        <p className="text-sm">
                          <span className="font-medium text-indigo-900">Rekomendasi: </span>
                          <span className="text-indigo-700">
                            {relatedAnalysis.recommendation === 'Enrichment' ? 'Pengayaan - Tingkatkan dengan materi lebih menantang' :
                             relatedAnalysis.recommendation === 'Reinforcement' ? 'Penguatan - Perkuat pemahaman konsep dasar' :
                             'Remedial - Pelajari ulang materi yang belum dipahami'}
                          </span>
                        </p>
                      </div>
                    )}
                    
                    {/* Integrity Warning */}
                    {result.tab_violations > 0 && (
                      <div className="mt-2 p-2 bg-amber-50 rounded-lg">
                        <p className="text-xs text-amber-700">
                          ⚠️ Terdeteksi {result.tab_violations} pelanggaran integritas selama asesmen
                        </p>
                      </div>
                    )}
                  </CardContent>
                </Card>
              );
            })}
          </div>
        )}
      </div>
    </Layout>
  );
};

export default StudentResultsPage;
