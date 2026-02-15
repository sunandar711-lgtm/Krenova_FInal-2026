import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { RadioGroup, RadioGroupItem } from '../../components/ui/radio-group';
import { Label } from '../../components/ui/label';
import { Progress } from '../../components/ui/progress';
import { Badge } from '../../components/ui/badge';
import ANBKStimulus from '../../components/ANBKStimulus';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '../../components/ui/alert-dialog';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  ArrowLeft, 
  ArrowRight,
  Clock,
  AlertTriangle,
  Loader2,
  CheckCircle2,
  Trophy,
  Target,
  BookOpen,
  FileText
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const AssessmentPage = () => {
  const { subjectId } = useParams();
  const navigate = useNavigate();
  
  const [phase, setPhase] = useState('intro'); // intro, assessment, result
  const [subject, setSubject] = useState(null);
  const [progress, setProgress] = useState(null);
  const [session, setSession] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [stimulusGroups, setStimulusGroups] = useState([]);
  const [answers, setAnswers] = useState({});
  const [currentGroupIndex, setCurrentGroupIndex] = useState(0);
  const [currentQuestionInGroup, setCurrentQuestionInGroup] = useState(0);
  const [timeLeft, setTimeLeft] = useState(60 * 60); // 60 minutes in seconds
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [showViolationAlert, setShowViolationAlert] = useState(false);

  useEffect(() => {
    fetchInitialData();
  }, [subjectId]);

  // Timer
  useEffect(() => {
    let timer;
    if (phase === 'assessment' && timeLeft > 0) {
      timer = setInterval(() => {
        setTimeLeft(prev => {
          if (prev <= 1) {
            handleTimeUp();
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }
    return () => clearInterval(timer);
  }, [phase, timeLeft]);

  // Tab visibility detection
  useEffect(() => {
    if (phase !== 'assessment') return;

    const handleVisibilityChange = () => {
      if (document.hidden) {
        logViolation();
      }
    };

    const handleBlur = () => {
      logViolation();
    };

    document.addEventListener('visibilitychange', handleVisibilityChange);
    window.addEventListener('blur', handleBlur);

    return () => {
      document.removeEventListener('visibilitychange', handleVisibilityChange);
      window.removeEventListener('blur', handleBlur);
    };
  }, [phase, session]);

  const logViolation = async () => {
    if (!session) return;
    
    try {
      await axios.post(`${API_URL}/api/assessment/tab-violation`, {
        session_id: session.session_id,
        timestamp: new Date().toISOString()
      });
      
      setShowViolationAlert(true);
    } catch (error) {
      console.error('Error logging violation:', error);
    }
  };

  const handleViolationConfirm = () => {
    setShowViolationAlert(false);
    // Reset assessment
    setPhase('intro');
    setSession(null);
    setQuestions([]);
    setStimulusGroups([]);
    setAnswers({});
    setCurrentGroupIndex(0);
    setCurrentQuestionInGroup(0);
    setTimeLeft(60 * 60);
    toast.error('Asesmen diulang karena pelanggaran integritas');
  };

  const fetchInitialData = async () => {
    try {
      setLoading(true);
      
      // Fetch subject info
      const subjectsRes = await axios.get(`${API_URL}/api/subjects`);
      const subj = subjectsRes.data.find(s => s.id === subjectId);
      setSubject(subj);
      
      // Fetch pre-assessment progress
      const progressRes = await axios.get(`${API_URL}/api/pre-assessment/${subjectId}`);
      setProgress(progressRes.data);
      
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Gagal memuat data');
    } finally {
      setLoading(false);
    }
  };

  const startAssessment = async () => {
    try {
      setLoading(true);
      
      const response = await axios.post(`${API_URL}/api/assessment/start?subject_id=${subjectId}`);
      
      setSession(response.data);
      setQuestions(response.data.questions);
      setStimulusGroups(response.data.stimulus_groups || []);
      setTimeLeft(response.data.time_limit * 60);
      setPhase('assessment');
      
      // Request fullscreen
      try {
        await document.documentElement.requestFullscreen();
      } catch (e) {
        console.log('Fullscreen not supported');
      }
      
      toast.success('Asesmen dimulai!');
    } catch (error) {
      console.error('Error starting assessment:', error);
      toast.error(error.response?.data?.detail || 'Gagal memulai asesmen');
    } finally {
      setLoading(false);
    }
  };

  const handleTimeUp = async () => {
    toast.warning('Waktu habis! Jawaban akan dikirim otomatis.');
    await submitAssessment();
  };

  const submitAssessment = async () => {
    if (submitting) return;
    
    setSubmitting(true);
    
    try {
      // Exit fullscreen
      if (document.fullscreenElement) {
        await document.exitFullscreen();
      }
      
      const answersArray = questions.map((q) => ({
        question_id: q.id,
        answer: answers[q.id] ?? -1
      }));
      
      const response = await axios.post(
        `${API_URL}/api/assessment/submit?session_id=${session.session_id}`,
        answersArray
      );
      
      setResult(response.data);
      setPhase('result');
      
      toast.success('Asesmen berhasil diselesaikan!');
    } catch (error) {
      console.error('Error submitting assessment:', error);
      toast.error('Gagal mengirim jawaban');
    } finally {
      setSubmitting(false);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  // Calculate current question index across all groups
  const getCurrentGlobalIndex = () => {
    let index = 0;
    for (let i = 0; i < currentGroupIndex; i++) {
      index += stimulusGroups[i]?.questions?.length || 0;
    }
    return index + currentQuestionInGroup;
  };

  // Navigate between questions
  const goToNext = () => {
    const currentGroup = stimulusGroups[currentGroupIndex];
    if (!currentGroup) return;

    if (currentQuestionInGroup < currentGroup.questions.length - 1) {
      setCurrentQuestionInGroup(prev => prev + 1);
    } else if (currentGroupIndex < stimulusGroups.length - 1) {
      setCurrentGroupIndex(prev => prev + 1);
      setCurrentQuestionInGroup(0);
    }
  };

  const goToPrevious = () => {
    if (currentQuestionInGroup > 0) {
      setCurrentQuestionInGroup(prev => prev - 1);
    } else if (currentGroupIndex > 0) {
      setCurrentGroupIndex(prev => prev - 1);
      const prevGroup = stimulusGroups[currentGroupIndex - 1];
      setCurrentQuestionInGroup(prevGroup?.questions?.length - 1 || 0);
    }
  };

  const goToQuestion = (globalIndex) => {
    let count = 0;
    for (let g = 0; g < stimulusGroups.length; g++) {
      const group = stimulusGroups[g];
      for (let q = 0; q < group.questions.length; q++) {
        if (count === globalIndex) {
          setCurrentGroupIndex(g);
          setCurrentQuestionInGroup(q);
          return;
        }
        count++;
      }
    }
  };

  const isLastQuestion = () => {
    const isLastGroup = currentGroupIndex === stimulusGroups.length - 1;
    const currentGroup = stimulusGroups[currentGroupIndex];
    const isLastInGroup = currentQuestionInGroup === (currentGroup?.questions?.length || 1) - 1;
    return isLastGroup && isLastInGroup;
  };

  const isFirstQuestion = () => {
    return currentGroupIndex === 0 && currentQuestionInGroup === 0;
  };

  const answeredCount = Object.keys(answers).length;
  const currentGroup = stimulusGroups[currentGroupIndex];
  const currentQuestion = currentGroup?.questions?.[currentQuestionInGroup];
  const globalIndex = getCurrentGlobalIndex();

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  // Intro Phase
  if (phase === 'intro') {
    const canStart = progress?.is_ready;
    
    return (
      <div className="min-h-screen bg-slate-50" data-testid="assessment-intro">
        <div className="container-app py-8">
          <Link to="/student">
            <Button variant="ghost" className="mb-6" data-testid="back-button">
              <ArrowLeft className="w-4 h-4 mr-2" />
              Kembali
            </Button>
          </Link>
          
          <Card className="max-w-2xl mx-auto">
            <CardHeader className="text-center">
              <div className="w-16 h-16 rounded-full bg-indigo-100 flex items-center justify-center mx-auto mb-4">
                <BookOpen className="w-8 h-8 text-indigo-600" />
              </div>
              <CardTitle className="text-2xl">Asesmen Utama (Format ANBK)</CardTitle>
              <p className="text-slate-600">{subject?.name}</p>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* ANBK Format Notice */}
              <div className="p-4 bg-indigo-50 border border-indigo-200 rounded-lg">
                <div className="flex items-start gap-3">
                  <FileText className="w-5 h-5 text-indigo-600 flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="font-medium text-indigo-800">Format ANBK (Asesmen Nasional)</p>
                    <p className="text-sm text-indigo-700 mt-1">
                      Soal disajikan dengan <strong>stimulus</strong> (teks, tabel, atau diagram) yang diikuti beberapa pertanyaan terkait.
                    </p>
                  </div>
                </div>
              </div>

              {/* Eligibility Check */}
              {!canStart ? (
                <div className="p-4 bg-amber-50 border border-amber-200 rounded-lg">
                  <div className="flex items-start gap-3">
                    <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
                    <div>
                      <p className="font-medium text-amber-800">Anda belum memenuhi syarat</p>
                      <p className="text-sm text-amber-700 mt-1">
                        Selesaikan pra-asesmen terlebih dahulu:
                      </p>
                      <ul className="text-sm text-amber-700 mt-2 space-y-1">
                        <li>• Interaksi Chatbot: {progress?.chat_interactions || 0}/3 {progress?.chat_interactions >= 3 ? '✓' : ''}</li>
                        <li>• Latihan Selesai: {progress?.practice_completed || 0}/3 {progress?.practice_completed >= 3 ? '✓' : ''}</li>
                        <li>• Skor Kesiapan: {Math.round(progress?.readiness_score || 0)}%/70% {progress?.readiness_score >= 70 ? '✓' : ''}</li>
                      </ul>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-lg">
                  <div className="flex items-center gap-3">
                    <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                    <p className="font-medium text-emerald-800">Anda memenuhi syarat untuk asesmen!</p>
                  </div>
                </div>
              )}
              
              {/* Rules */}
              <div className="space-y-3">
                <h3 className="font-semibold text-slate-900">Aturan Asesmen:</h3>
                <ul className="space-y-2 text-sm text-slate-600">
                  <li className="flex items-start gap-2">
                    <Clock className="w-4 h-4 text-indigo-600 flex-shrink-0 mt-0.5" />
                    Waktu pengerjaan: 60 menit
                  </li>
                  <li className="flex items-start gap-2">
                    <Target className="w-4 h-4 text-indigo-600 flex-shrink-0 mt-0.5" />
                    Jumlah soal: 20 soal (Literasi & Numerasi)
                  </li>
                  <li className="flex items-start gap-2">
                    <AlertTriangle className="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5" />
                    <span className="text-amber-700 font-medium">
                      Perpindahan tab/aplikasi akan terdeteksi dan asesmen akan diulang dari awal
                    </span>
                  </li>
                </ul>
              </div>
              
              {/* Start Button */}
              <div className="flex justify-center pt-4">
                <Button 
                  onClick={startAssessment}
                  disabled={!canStart || loading}
                  className="btn-primary text-lg px-8 py-6"
                  data-testid="start-assessment-button"
                >
                  {loading ? (
                    <Loader2 className="w-5 h-5 animate-spin mr-2" />
                  ) : null}
                  {canStart ? 'Mulai Asesmen' : 'Belum Memenuhi Syarat'}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
        
        {/* Footer */}
        <footer className="fixed bottom-0 left-0 right-0 bg-slate-800 text-white py-3 text-center text-sm">
          <p>Design By Sunandar Ero, S.Kom</p>
        </footer>
      </div>
    );
  }

  // Assessment Phase
  if (phase === 'assessment') {
    return (
      <div className="assessment-fullscreen bg-slate-50 min-h-screen" data-testid="assessment-active">
        {/* Top Bar */}
        <div className="sticky top-0 bg-white border-b border-slate-200 shadow-sm z-10">
          <div className="container-app py-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <Badge variant="outline" className="text-indigo-700 border-indigo-200">
                  {subject?.name}
                </Badge>
                <span className="text-sm text-slate-600">
                  Soal {globalIndex + 1} dari {questions.length}
                </span>
                <Badge className="bg-amber-100 text-amber-700">
                  Stimulus {currentGroupIndex + 1}/{stimulusGroups.length}
                </Badge>
              </div>
              <div className="flex items-center gap-4">
                <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full ${
                  timeLeft < 300 ? 'bg-red-100 text-red-700' : 'bg-slate-100 text-slate-700'
                }`}>
                  <Clock className="w-4 h-4" />
                  <span className="font-mono font-medium">{formatTime(timeLeft)}</span>
                </div>
                <Badge className="bg-emerald-100 text-emerald-700">
                  {answeredCount}/{questions.length} terjawab
                </Badge>
              </div>
            </div>
            <Progress 
              value={(globalIndex + 1) / questions.length * 100} 
              className="h-1 mt-3" 
            />
          </div>
        </div>

        {/* Content */}
        <div className="container-app py-6">
          <div className="max-w-4xl mx-auto">
            {/* ANBK Stimulus Display */}
            {currentGroup?.stimulus && (
              <ANBKStimulus 
                stimulus={currentGroup.stimulus} 
                stimulusType={currentGroup.stimulus_type}
              />
            )}

            {/* Question Card */}
            <Card className="border-0 shadow-lg">
              <CardHeader className="bg-white rounded-t-lg">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <Badge variant="outline" className={
                      currentQuestion?.question_type === 'literacy' 
                        ? 'border-indigo-200 text-indigo-700' 
                        : 'border-emerald-200 text-emerald-700'
                    }>
                      {currentQuestion?.question_type === 'literacy' ? 'Literasi' : 'Numerasi'}
                    </Badge>
                    <Badge variant="outline" className="border-slate-200 text-slate-600">
                      {currentQuestion?.cognitive_level === 'menemukan_informasi' ? 'Menemukan Informasi' :
                       currentQuestion?.cognitive_level === 'interpretasi' ? 'Interpretasi' : 'Evaluasi'}
                    </Badge>
                  </div>
                  <span className="text-sm text-slate-500">
                    Pertanyaan {currentQuestionInGroup + 1} dari {currentGroup?.questions?.length} (Stimulus ini)
                  </span>
                </div>
                <CardTitle className="text-lg leading-relaxed" data-testid="question-text">
                  {currentQuestion?.question_text}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4 bg-white rounded-b-lg">
                <RadioGroup
                  value={answers[currentQuestion?.id]?.toString()}
                  onValueChange={(value) => setAnswers(prev => ({
                    ...prev,
                    [currentQuestion?.id]: parseInt(value)
                  }))}
                >
                  {currentQuestion?.options?.map((option, index) => (
                    <div 
                      key={index}
                      className={`flex items-center space-x-3 p-4 rounded-lg border transition-all cursor-pointer ${
                        answers[currentQuestion?.id] === index 
                          ? 'border-indigo-500 bg-indigo-50' 
                          : 'border-slate-200 hover:border-indigo-300 hover:bg-slate-50'
                      }`}
                      data-testid={`option-${index}`}
                    >
                      <RadioGroupItem value={index.toString()} id={`option-${index}`} />
                      <Label htmlFor={`option-${index}`} className="flex-1 cursor-pointer text-slate-700">
                        {option}
                      </Label>
                    </div>
                  ))}
                </RadioGroup>

                {/* Navigation */}
                <div className="flex justify-between pt-6">
                  <Button
                    variant="outline"
                    onClick={goToPrevious}
                    disabled={isFirstQuestion()}
                    data-testid="prev-question-button"
                  >
                    <ArrowLeft className="w-4 h-4 mr-2" />
                    Sebelumnya
                  </Button>
                  
                  {!isLastQuestion() ? (
                    <Button
                      onClick={goToNext}
                      className="btn-primary"
                      data-testid="next-question-button"
                    >
                      Selanjutnya
                      <ArrowRight className="w-4 h-4 ml-2" />
                    </Button>
                  ) : (
                    <Button
                      onClick={submitAssessment}
                      disabled={submitting}
                      className="bg-emerald-600 hover:bg-emerald-700 text-white"
                      data-testid="submit-assessment-button"
                    >
                      {submitting ? (
                        <Loader2 className="w-4 h-4 animate-spin mr-2" />
                      ) : null}
                      Selesai & Kirim
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>

            {/* Question Navigator */}
            <div className="mt-6 bg-white rounded-lg p-4 shadow">
              <p className="text-sm text-slate-600 mb-3 font-medium">Navigasi Soal:</p>
              <div className="flex flex-wrap gap-2">
                {questions.map((q, index) => (
                  <button
                    key={index}
                    onClick={() => goToQuestion(index)}
                    className={`w-10 h-10 rounded-lg text-sm font-medium transition-all ${
                      index === globalIndex
                        ? 'bg-indigo-600 text-white'
                        : answers[q.id] !== undefined
                        ? 'bg-emerald-100 text-emerald-700 border border-emerald-300'
                        : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                    }`}
                    data-testid={`nav-question-${index + 1}`}
                  >
                    {index + 1}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Violation Alert */}
        <AlertDialog open={showViolationAlert} onOpenChange={setShowViolationAlert}>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle className="flex items-center gap-2 text-red-600">
                <AlertTriangle className="w-5 h-5" />
                Peringatan: Pelanggaran Terdeteksi
              </AlertDialogTitle>
              <AlertDialogDescription>
                Sistem mendeteksi perpindahan tab atau aplikasi. Sesuai aturan, asesmen akan diulang dari awal.
              </AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogAction onClick={handleViolationConfirm} className="bg-red-600 hover:bg-red-700">
                Mengerti, Ulangi Asesmen
              </AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>
      </div>
    );
  }

  // Result Phase
  if (phase === 'result') {
    return (
      <div className="min-h-screen bg-slate-50" data-testid="assessment-result">
        <div className="container-app py-8">
          <Card className="max-w-2xl mx-auto">
            <CardHeader className="text-center">
              <div className="w-20 h-20 rounded-full bg-gradient-to-br from-indigo-100 to-emerald-100 flex items-center justify-center mx-auto mb-4">
                <Trophy className="w-10 h-10 text-amber-500" />
              </div>
              <CardTitle className="text-2xl">Asesmen Selesai!</CardTitle>
              <p className="text-slate-600">{subject?.name}</p>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Score */}
              <div className="text-center py-6 bg-gradient-to-br from-indigo-50 to-emerald-50 rounded-xl">
                <p className="text-sm text-slate-600 mb-2">Skor Anda</p>
                <p className="text-5xl font-bold text-indigo-600">{Math.round(result?.score || 0)}</p>
                <p className="text-slate-500">dari 100</p>
              </div>

              {/* Details */}
              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 bg-indigo-50 rounded-lg text-center">
                  <p className="text-2xl font-bold text-indigo-600">
                    {Math.round(result?.literacy_score || 0)}%
                  </p>
                  <p className="text-sm text-slate-600">Literasi</p>
                </div>
                <div className="p-4 bg-emerald-50 rounded-lg text-center">
                  <p className="text-2xl font-bold text-emerald-600">
                    {Math.round(result?.numeracy_score || 0)}%
                  </p>
                  <p className="text-sm text-slate-600">Numerasi</p>
                </div>
              </div>

              {/* Classification */}
              <div className="p-4 border rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-slate-600">Klasifikasi:</span>
                  <Badge className={
                    result?.classification === 'High' ? 'bg-emerald-100 text-emerald-700' :
                    result?.classification === 'Medium' ? 'bg-amber-100 text-amber-700' :
                    'bg-red-100 text-red-700'
                  }>
                    {result?.classification === 'High' ? 'Tinggi' :
                     result?.classification === 'Medium' ? 'Sedang' : 'Rendah'}
                  </Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-600">Rekomendasi:</span>
                  <Badge variant="outline" className="border-indigo-200 text-indigo-700">
                    {result?.recommendation === 'Enrichment' ? 'Pengayaan' :
                     result?.recommendation === 'Reinforcement' ? 'Penguatan' : 'Remedial'}
                  </Badge>
                </div>
              </div>

              {/* Summary */}
              <div className="text-center text-sm text-slate-600">
                <p>Jawaban benar: {result?.correct || 0} dari {result?.total || 0} soal</p>
                <p className="text-indigo-600 font-medium mt-1">+{result?.xp_gained || 0} XP diperoleh!</p>
              </div>

              {/* Actions */}
              <div className="flex justify-center gap-3 pt-4">
                <Link to="/student/results">
                  <Button variant="outline" data-testid="view-results-button">
                    Lihat Semua Hasil
                  </Button>
                </Link>
                <Link to="/student">
                  <Button className="btn-primary" data-testid="back-dashboard-button">
                    Kembali ke Dashboard
                  </Button>
                </Link>
              </div>
            </CardContent>
          </Card>
        </div>
        
        {/* Footer */}
        <footer className="fixed bottom-0 left-0 right-0 bg-slate-800 text-white py-3 text-center text-sm">
          <p>Design By Sunandar Ero, S.Kom</p>
        </footer>
      </div>
    );
  }

  return null;
};

export default AssessmentPage;
