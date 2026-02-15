import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import Layout from '../../components/Layout';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { RadioGroup, RadioGroupItem } from '../../components/ui/radio-group';
import { Label } from '../../components/ui/label';
import { Progress } from '../../components/ui/progress';
import { Badge } from '../../components/ui/badge';
import ANBKStimulus from '../../components/ANBKStimulus';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  ArrowLeft, 
  CheckCircle2, 
  XCircle, 
  ArrowRight,
  Loader2,
  Target,
  Trophy,
  RefreshCw,
  FileText
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const PracticePage = () => {
  const { subjectId } = useParams();
  const [subject, setSubject] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [stimulusGroups, setStimulusGroups] = useState([]);
  const [currentGroupIndex, setCurrentGroupIndex] = useState(0);
  const [currentQuestionInGroup, setCurrentQuestionInGroup] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [submitted, setSubmitted] = useState(false);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [stats, setStats] = useState({ correct: 0, total: 0 });

  useEffect(() => {
    fetchData();
  }, [subjectId]);

  const fetchData = async () => {
    try {
      setLoading(true);
      
      // Fetch subject info
      const subjectsRes = await axios.get(`${API_URL}/api/subjects`);
      const subj = subjectsRes.data.find(s => s.id === subjectId);
      setSubject(subj);
      
      // Fetch practice questions
      const questionsRes = await axios.get(`${API_URL}/api/practice/questions/${subjectId}`);
      
      // Handle new ANBK format
      if (questionsRes.data.stimulus_groups) {
        setQuestions(questionsRes.data.questions);
        setStimulusGroups(questionsRes.data.stimulus_groups);
      } else {
        // Fallback for old format
        setQuestions(questionsRes.data);
        setStimulusGroups([{ stimulus: null, questions: questionsRes.data }]);
      }
      
      // Fetch progress
      const progressRes = await axios.get(`${API_URL}/api/pre-assessment/${subjectId}`);
      setStats({
        correct: progressRes.data.practice_correct || 0,
        total: progressRes.data.practice_completed || 0
      });
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Gagal memuat soal latihan');
    } finally {
      setLoading(false);
    }
  };

  const getCurrentGlobalIndex = () => {
    let index = 0;
    for (let i = 0; i < currentGroupIndex; i++) {
      index += stimulusGroups[i]?.questions?.length || 0;
    }
    return index + currentQuestionInGroup;
  };

  const currentGroup = stimulusGroups[currentGroupIndex];
  const currentQuestion = currentGroup?.questions?.[currentQuestionInGroup];
  const globalIndex = getCurrentGlobalIndex();

  const handleSubmit = async () => {
    if (selectedAnswer === null) {
      toast.error('Pilih jawaban terlebih dahulu');
      return;
    }

    setSubmitting(true);
    
    try {
      const response = await axios.post(`${API_URL}/api/practice/submit`, {
        question_id: currentQuestion.id,
        answer: selectedAnswer
      });
      
      setResult(response.data);
      setSubmitted(true);
      
      // Update stats
      setStats(prev => ({
        correct: prev.correct + (response.data.correct ? 1 : 0),
        total: prev.total + 1
      }));
      
      if (response.data.correct) {
        toast.success(`Jawaban benar! +${response.data.xp_gained} XP 🎉`);
      } else {
        toast.error('Jawaban salah. Coba lagi!');
      }
    } catch (error) {
      console.error('Error submitting answer:', error);
      toast.error('Gagal mengirim jawaban');
    } finally {
      setSubmitting(false);
    }
  };

  const handleNext = () => {
    if (currentQuestionInGroup < currentGroup.questions.length - 1) {
      setCurrentQuestionInGroup(prev => prev + 1);
    } else if (currentGroupIndex < stimulusGroups.length - 1) {
      setCurrentGroupIndex(prev => prev + 1);
      setCurrentQuestionInGroup(0);
    }
    setSelectedAnswer(null);
    setSubmitted(false);
    setResult(null);
  };

  const isLastQuestion = () => {
    const isLastGroup = currentGroupIndex === stimulusGroups.length - 1;
    const isLastInGroup = currentQuestionInGroup === (currentGroup?.questions?.length || 1) - 1;
    return isLastGroup && isLastInGroup;
  };

  const handleRefresh = async () => {
    setCurrentGroupIndex(0);
    setCurrentQuestionInGroup(0);
    setSelectedAnswer(null);
    setSubmitted(false);
    setResult(null);
    await fetchData();
    toast.success('Soal berhasil di-refresh');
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

  const progress = ((globalIndex + 1) / questions.length) * 100;

  return (
    <Layout>
      <div className="container-app py-4 sm:py-6" data-testid="practice-page">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-4">
            <Link to="/student">
              <Button variant="ghost" size="icon" data-testid="back-button">
                <ArrowLeft className="w-5 h-5" />
              </Button>
            </Link>
            <div>
              <h1 className="text-lg font-semibold text-slate-900">
                Latihan Adaptif - {subject?.name}
              </h1>
              <p className="text-sm text-slate-500">Format ANBK dengan stimulus</p>
            </div>
          </div>
          <Button variant="outline" size="sm" onClick={handleRefresh} data-testid="refresh-button">
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh Soal
          </Button>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-3 gap-4 mb-6">
          <Card className="card-base">
            <CardContent className="p-4 text-center">
              <div className="w-10 h-10 rounded-full bg-emerald-100 flex items-center justify-center mx-auto mb-2">
                <CheckCircle2 className="w-5 h-5 text-emerald-600" />
              </div>
              <p className="text-2xl font-bold text-emerald-600">{stats.correct}</p>
              <p className="text-xs text-slate-500">Benar</p>
            </CardContent>
          </Card>
          <Card className="card-base">
            <CardContent className="p-4 text-center">
              <div className="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center mx-auto mb-2">
                <Target className="w-5 h-5 text-indigo-600" />
              </div>
              <p className="text-2xl font-bold text-indigo-600">{stats.total}</p>
              <p className="text-xs text-slate-500">Total</p>
            </CardContent>
          </Card>
          <Card className="card-base">
            <CardContent className="p-4 text-center">
              <div className="w-10 h-10 rounded-full bg-amber-100 flex items-center justify-center mx-auto mb-2">
                <Trophy className="w-5 h-5 text-amber-600" />
              </div>
              <p className="text-2xl font-bold text-amber-600">
                {stats.total > 0 ? Math.round((stats.correct / stats.total) * 100) : 0}%
              </p>
              <p className="text-xs text-slate-500">Akurasi</p>
            </CardContent>
          </Card>
        </div>

        {/* Progress */}
        <div className="mb-6">
          <div className="flex justify-between text-sm mb-2">
            <span className="text-slate-600">
              Soal {globalIndex + 1} dari {questions.length}
              {stimulusGroups.length > 1 && (
                <span className="ml-2 text-indigo-600">
                  (Stimulus {currentGroupIndex + 1}/{stimulusGroups.length})
                </span>
              )}
            </span>
            <span className="font-medium text-slate-900">{Math.round(progress)}%</span>
          </div>
          <Progress value={progress} className="h-2" />
        </div>

        {/* ANBK Stimulus Display */}
        {currentGroup?.stimulus && (
          <ANBKStimulus 
            stimulus={currentGroup.stimulus} 
            stimulusType={currentGroup.stimulus_type}
          />
        )}

        {/* Question Card */}
        {currentQuestion ? (
          <Card className="card-base animate-fade-in">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Badge variant="outline" className={
                    currentQuestion.question_type === 'literacy' 
                      ? 'border-indigo-200 text-indigo-700' 
                      : 'border-emerald-200 text-emerald-700'
                  }>
                    {currentQuestion.question_type === 'literacy' ? 'Literasi' : 'Numerasi'}
                  </Badge>
                  <Badge variant="outline" className={
                    currentQuestion.difficulty === 'easy' 
                      ? 'border-emerald-200 text-emerald-700' 
                      : currentQuestion.difficulty === 'hard'
                      ? 'border-red-200 text-red-700'
                      : 'border-amber-200 text-amber-700'
                  }>
                    {currentQuestion.difficulty === 'easy' ? 'Mudah' : currentQuestion.difficulty === 'hard' ? 'Sulit' : 'Sedang'}
                  </Badge>
                </div>
                {currentGroup?.stimulus && (
                  <Badge variant="outline" className="border-slate-200 text-slate-600">
                    <FileText className="w-3 h-3 mr-1" />
                    Pertanyaan {currentQuestionInGroup + 1}/{currentGroup.questions.length}
                  </Badge>
                )}
              </div>
              <CardTitle className="text-lg mt-4 leading-relaxed" data-testid="question-text">
                {currentQuestion.question_text}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <RadioGroup
                value={selectedAnswer?.toString()}
                onValueChange={(value) => setSelectedAnswer(parseInt(value))}
                disabled={submitted}
              >
                {currentQuestion.options?.map((option, index) => {
                  let optionClass = "flex items-center space-x-3 p-4 rounded-lg border transition-all cursor-pointer ";
                  
                  if (submitted) {
                    if (index === result?.correct_answer) {
                      optionClass += "border-emerald-500 bg-emerald-50";
                    } else if (index === selectedAnswer && !result?.correct) {
                      optionClass += "border-red-500 bg-red-50";
                    } else {
                      optionClass += "border-slate-200 opacity-50";
                    }
                  } else {
                    optionClass += selectedAnswer === index 
                      ? "border-indigo-500 bg-indigo-50" 
                      : "border-slate-200 hover:border-indigo-300 hover:bg-slate-50";
                  }
                  
                  return (
                    <div key={index} className={optionClass} data-testid={`option-${index}`}>
                      <RadioGroupItem 
                        value={index.toString()} 
                        id={`option-${index}`}
                        disabled={submitted}
                      />
                      <Label 
                        htmlFor={`option-${index}`} 
                        className="flex-1 cursor-pointer text-slate-700"
                      >
                        {option}
                      </Label>
                      {submitted && index === result?.correct_answer && (
                        <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                      )}
                      {submitted && index === selectedAnswer && !result?.correct && (
                        <XCircle className="w-5 h-5 text-red-600" />
                      )}
                    </div>
                  );
                })}
              </RadioGroup>

              {/* Explanation */}
              {submitted && result && (
                <div className={`p-4 rounded-lg ${result.correct ? 'bg-emerald-50 border border-emerald-200' : 'bg-amber-50 border border-amber-200'}`}>
                  <p className="text-sm font-medium text-slate-900 mb-1">Penjelasan:</p>
                  <p className="text-sm text-slate-700">{result.explanation}</p>
                  {result.xp_gained > 0 && (
                    <p className="text-sm font-medium text-indigo-600 mt-2">+{result.xp_gained} XP diperoleh!</p>
                  )}
                </div>
              )}

              {/* Actions */}
              <div className="flex justify-end gap-3 pt-4">
                {!submitted ? (
                  <Button 
                    onClick={handleSubmit}
                    disabled={selectedAnswer === null || submitting}
                    className="btn-primary"
                    data-testid="submit-answer-button"
                  >
                    {submitting ? (
                      <Loader2 className="w-4 h-4 animate-spin mr-2" />
                    ) : null}
                    Kirim Jawaban
                  </Button>
                ) : !isLastQuestion() ? (
                  <Button 
                    onClick={handleNext}
                    className="btn-primary"
                    data-testid="next-question-button"
                  >
                    Soal Berikutnya
                    <ArrowRight className="w-4 h-4 ml-2" />
                  </Button>
                ) : (
                  <div className="flex gap-3">
                    <Button 
                      variant="outline"
                      onClick={handleRefresh}
                      data-testid="practice-more-button"
                    >
                      <RefreshCw className="w-4 h-4 mr-2" />
                      Latihan Lagi
                    </Button>
                    <Link to="/student">
                      <Button className="btn-primary" data-testid="back-dashboard-button">
                        Kembali ke Dashboard
                      </Button>
                    </Link>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        ) : (
          <Card className="card-base">
            <CardContent className="p-8 text-center">
              <div className="w-16 h-16 rounded-full bg-slate-100 flex items-center justify-center mx-auto mb-4">
                <Target className="w-8 h-8 text-slate-400" />
              </div>
              <p className="text-slate-600 mb-4">Tidak ada soal tersedia untuk latihan ini.</p>
              <Link to="/student">
                <Button className="btn-primary">Kembali ke Dashboard</Button>
              </Link>
            </CardContent>
          </Card>
        )}
      </div>
    </Layout>
  );
};

export default PracticePage;
