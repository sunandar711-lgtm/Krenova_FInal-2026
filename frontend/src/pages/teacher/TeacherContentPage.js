import { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Textarea } from '../../components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Badge } from '../../components/ui/badge';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
  DialogFooter,
} from '../../components/ui/dialog';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  Plus, 
  Trash2, 
  BookOpen, 
  FileText,
  Loader2,
  Edit
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const TeacherContentPage = () => {
  const [subjects, setSubjects] = useState([]);
  const [selectedSubject, setSelectedSubject] = useState('');
  const [materials, setMaterials] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  
  // Material form
  const [materialDialogOpen, setMaterialDialogOpen] = useState(false);
  const [materialForm, setMaterialForm] = useState({
    title: '',
    content: '',
    topic: '',
    material_type: 'literacy'
  });
  
  // Question form
  const [questionDialogOpen, setQuestionDialogOpen] = useState(false);
  const [questionForm, setQuestionForm] = useState({
    topic: '',
    question_text: '',
    options: ['', '', '', ''],
    correct_answer: 0,
    explanation: '',
    difficulty: 'medium',
    question_type: 'literacy'
  });

  useEffect(() => {
    fetchSubjects();
  }, []);

  useEffect(() => {
    if (selectedSubject) {
      fetchContent();
    }
  }, [selectedSubject]);

  const fetchSubjects = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/subjects`);
      setSubjects(response.data);
      if (response.data.length > 0) {
        setSelectedSubject(response.data[0].id);
      }
    } catch (error) {
      console.error('Error fetching subjects:', error);
    }
  };

  const fetchContent = async () => {
    try {
      setLoading(true);
      const [materialsRes, questionsRes] = await Promise.all([
        axios.get(`${API_URL}/api/materials/${selectedSubject}`),
        axios.get(`${API_URL}/api/questions/${selectedSubject}`)
      ]);
      setMaterials(materialsRes.data);
      setQuestions(questionsRes.data);
    } catch (error) {
      console.error('Error fetching content:', error);
      toast.error('Gagal memuat konten');
    } finally {
      setLoading(false);
    }
  };

  const handleAddMaterial = async () => {
    if (!materialForm.title || !materialForm.content || !materialForm.topic) {
      toast.error('Lengkapi semua field yang diperlukan');
      return;
    }
    
    setSubmitting(true);
    try {
      await axios.post(`${API_URL}/api/materials`, {
        ...materialForm,
        subject_id: selectedSubject
      });
      
      toast.success('Materi berhasil ditambahkan');
      setMaterialDialogOpen(false);
      setMaterialForm({ title: '', content: '', topic: '', material_type: 'literacy' });
      fetchContent();
    } catch (error) {
      console.error('Error adding material:', error);
      toast.error('Gagal menambahkan materi');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteMaterial = async (materialId) => {
    if (!window.confirm('Yakin ingin menghapus materi ini?')) return;
    
    try {
      await axios.delete(`${API_URL}/api/materials/${materialId}`);
      toast.success('Materi berhasil dihapus');
      fetchContent();
    } catch (error) {
      console.error('Error deleting material:', error);
      toast.error('Gagal menghapus materi');
    }
  };

  const handleAddQuestion = async () => {
    if (!questionForm.topic || !questionForm.question_text || !questionForm.explanation) {
      toast.error('Lengkapi semua field yang diperlukan');
      return;
    }
    
    if (questionForm.options.some(opt => !opt.trim())) {
      toast.error('Semua pilihan jawaban harus diisi');
      return;
    }
    
    setSubmitting(true);
    try {
      await axios.post(`${API_URL}/api/questions`, {
        ...questionForm,
        subject_id: selectedSubject
      });
      
      toast.success('Soal berhasil ditambahkan');
      setQuestionDialogOpen(false);
      setQuestionForm({
        topic: '',
        question_text: '',
        options: ['', '', '', ''],
        correct_answer: 0,
        explanation: '',
        difficulty: 'medium',
        question_type: 'literacy'
      });
      fetchContent();
    } catch (error) {
      console.error('Error adding question:', error);
      toast.error('Gagal menambahkan soal');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteQuestion = async (questionId) => {
    if (!window.confirm('Yakin ingin menghapus soal ini?')) return;
    
    try {
      await axios.delete(`${API_URL}/api/questions/${questionId}`);
      toast.success('Soal berhasil dihapus');
      fetchContent();
    } catch (error) {
      console.error('Error deleting question:', error);
      toast.error('Gagal menghapus soal');
    }
  };

  const updateQuestionOption = (index, value) => {
    const newOptions = [...questionForm.options];
    newOptions[index] = value;
    setQuestionForm({ ...questionForm, options: newOptions });
  };

  return (
    <Layout>
      <div className="container-app py-6 sm:py-8" data-testid="teacher-content-page">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Kelola Konten</h1>
            <p className="text-slate-600">Tambah dan kelola materi serta soal</p>
          </div>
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
        </div>

        {/* Tabs */}
        <Tabs defaultValue="materials" className="space-y-4">
          <TabsList>
            <TabsTrigger value="materials" data-testid="tab-materials">
              <BookOpen className="w-4 h-4 mr-2" />
              Materi ({materials.length})
            </TabsTrigger>
            <TabsTrigger value="questions" data-testid="tab-questions">
              <FileText className="w-4 h-4 mr-2" />
              Soal ({questions.length})
            </TabsTrigger>
          </TabsList>

          {/* Materials Tab */}
          <TabsContent value="materials">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-lg font-semibold">Materi Pembelajaran</h2>
              <Dialog open={materialDialogOpen} onOpenChange={setMaterialDialogOpen}>
                <DialogTrigger asChild>
                  <Button className="btn-primary" data-testid="add-material-button">
                    <Plus className="w-4 h-4 mr-2" />
                    Tambah Materi
                  </Button>
                </DialogTrigger>
                <DialogContent className="max-w-2xl">
                  <DialogHeader>
                    <DialogTitle>Tambah Materi Baru</DialogTitle>
                    <DialogDescription>
                      Tambahkan materi pembelajaran untuk siswa
                    </DialogDescription>
                  </DialogHeader>
                  <div className="space-y-4 py-4">
                    <div className="space-y-2">
                      <Label>Judul Materi</Label>
                      <Input
                        value={materialForm.title}
                        onChange={(e) => setMaterialForm({ ...materialForm, title: e.target.value })}
                        placeholder="Masukkan judul materi"
                        data-testid="material-title-input"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Topik</Label>
                      <Input
                        value={materialForm.topic}
                        onChange={(e) => setMaterialForm({ ...materialForm, topic: e.target.value })}
                        placeholder="Masukkan topik"
                        data-testid="material-topic-input"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Jenis Materi</Label>
                      <Select 
                        value={materialForm.material_type} 
                        onValueChange={(value) => setMaterialForm({ ...materialForm, material_type: value })}
                      >
                        <SelectTrigger data-testid="material-type-select">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="literacy">Literasi</SelectItem>
                          <SelectItem value="numeracy">Numerasi</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="space-y-2">
                      <Label>Konten Materi</Label>
                      <Textarea
                        value={materialForm.content}
                        onChange={(e) => setMaterialForm({ ...materialForm, content: e.target.value })}
                        placeholder="Masukkan konten materi pembelajaran"
                        rows={6}
                        data-testid="material-content-input"
                      />
                    </div>
                  </div>
                  <DialogFooter>
                    <Button variant="outline" onClick={() => setMaterialDialogOpen(false)}>
                      Batal
                    </Button>
                    <Button onClick={handleAddMaterial} disabled={submitting} className="btn-primary">
                      {submitting ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                      Simpan
                    </Button>
                  </DialogFooter>
                </DialogContent>
              </Dialog>
            </div>

            {loading ? (
              <div className="flex justify-center py-8">
                <Loader2 className="w-6 h-6 animate-spin text-indigo-600" />
              </div>
            ) : materials.length === 0 ? (
              <Card className="card-base">
                <CardContent className="py-8 text-center">
                  <BookOpen className="w-12 h-12 text-slate-300 mx-auto mb-4" />
                  <p className="text-slate-600">Belum ada materi. Tambahkan materi pertama!</p>
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-4">
                {materials.map((material) => (
                  <Card key={material.id} className="card-base">
                    <CardContent className="p-4">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-2">
                            <h3 className="font-semibold text-slate-900">{material.title}</h3>
                            <Badge variant="outline" className={
                              material.material_type === 'literacy' 
                                ? 'border-indigo-200 text-indigo-700' 
                                : 'border-emerald-200 text-emerald-700'
                            }>
                              {material.material_type === 'literacy' ? 'Literasi' : 'Numerasi'}
                            </Badge>
                          </div>
                          <p className="text-sm text-slate-500 mb-2">Topik: {material.topic}</p>
                          <p className="text-sm text-slate-600 line-clamp-3">{material.content}</p>
                        </div>
                        <Button 
                          variant="ghost" 
                          size="icon"
                          onClick={() => handleDeleteMaterial(material.id)}
                          className="text-red-600 hover:text-red-700 hover:bg-red-50"
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </TabsContent>

          {/* Questions Tab */}
          <TabsContent value="questions">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-lg font-semibold">Bank Soal</h2>
              <Dialog open={questionDialogOpen} onOpenChange={setQuestionDialogOpen}>
                <DialogTrigger asChild>
                  <Button className="btn-primary" data-testid="add-question-button">
                    <Plus className="w-4 h-4 mr-2" />
                    Tambah Soal
                  </Button>
                </DialogTrigger>
                <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
                  <DialogHeader>
                    <DialogTitle>Tambah Soal Baru</DialogTitle>
                    <DialogDescription>
                      Tambahkan soal untuk latihan dan asesmen
                    </DialogDescription>
                  </DialogHeader>
                  <div className="space-y-4 py-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label>Topik</Label>
                        <Input
                          value={questionForm.topic}
                          onChange={(e) => setQuestionForm({ ...questionForm, topic: e.target.value })}
                          placeholder="Masukkan topik"
                          data-testid="question-topic-input"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Jenis Soal</Label>
                        <Select 
                          value={questionForm.question_type} 
                          onValueChange={(value) => setQuestionForm({ ...questionForm, question_type: value })}
                        >
                          <SelectTrigger data-testid="question-type-select">
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="literacy">Literasi</SelectItem>
                            <SelectItem value="numeracy">Numerasi</SelectItem>
                          </SelectContent>
                        </Select>
                      </div>
                    </div>
                    <div className="space-y-2">
                      <Label>Tingkat Kesulitan</Label>
                      <Select 
                        value={questionForm.difficulty} 
                        onValueChange={(value) => setQuestionForm({ ...questionForm, difficulty: value })}
                      >
                        <SelectTrigger data-testid="question-difficulty-select">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="easy">Mudah</SelectItem>
                          <SelectItem value="medium">Sedang</SelectItem>
                          <SelectItem value="hard">Sulit</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="space-y-2">
                      <Label>Pertanyaan</Label>
                      <Textarea
                        value={questionForm.question_text}
                        onChange={(e) => setQuestionForm({ ...questionForm, question_text: e.target.value })}
                        placeholder="Masukkan pertanyaan"
                        rows={3}
                        data-testid="question-text-input"
                      />
                    </div>
                    <div className="space-y-3">
                      <Label>Pilihan Jawaban</Label>
                      {questionForm.options.map((option, index) => (
                        <div key={index} className="flex items-center gap-2">
                          <input
                            type="radio"
                            name="correct_answer"
                            checked={questionForm.correct_answer === index}
                            onChange={() => setQuestionForm({ ...questionForm, correct_answer: index })}
                            className="w-4 h-4 text-indigo-600"
                          />
                          <Input
                            value={option}
                            onChange={(e) => updateQuestionOption(index, e.target.value)}
                            placeholder={`Pilihan ${String.fromCharCode(65 + index)}`}
                            className="flex-1"
                            data-testid={`question-option-${index}-input`}
                          />
                        </div>
                      ))}
                      <p className="text-xs text-slate-500">Pilih radio button untuk menandai jawaban yang benar</p>
                    </div>
                    <div className="space-y-2">
                      <Label>Penjelasan Jawaban</Label>
                      <Textarea
                        value={questionForm.explanation}
                        onChange={(e) => setQuestionForm({ ...questionForm, explanation: e.target.value })}
                        placeholder="Jelaskan mengapa jawaban tersebut benar"
                        rows={3}
                        data-testid="question-explanation-input"
                      />
                    </div>
                  </div>
                  <DialogFooter>
                    <Button variant="outline" onClick={() => setQuestionDialogOpen(false)}>
                      Batal
                    </Button>
                    <Button onClick={handleAddQuestion} disabled={submitting} className="btn-primary">
                      {submitting ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                      Simpan
                    </Button>
                  </DialogFooter>
                </DialogContent>
              </Dialog>
            </div>

            {loading ? (
              <div className="flex justify-center py-8">
                <Loader2 className="w-6 h-6 animate-spin text-indigo-600" />
              </div>
            ) : questions.length === 0 ? (
              <Card className="card-base">
                <CardContent className="py-8 text-center">
                  <FileText className="w-12 h-12 text-slate-300 mx-auto mb-4" />
                  <p className="text-slate-600">Belum ada soal. Tambahkan soal pertama!</p>
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-4">
                {questions.map((question, index) => (
                  <Card key={question.id} className="card-base">
                    <CardContent className="p-4">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-2">
                            <span className="text-sm font-medium text-slate-500">#{index + 1}</span>
                            <Badge variant="outline" className={
                              question.question_type === 'literacy' 
                                ? 'border-indigo-200 text-indigo-700' 
                                : 'border-emerald-200 text-emerald-700'
                            }>
                              {question.question_type === 'literacy' ? 'Literasi' : 'Numerasi'}
                            </Badge>
                            <Badge variant="outline" className={
                              question.difficulty === 'easy' ? 'border-emerald-200 text-emerald-700' :
                              question.difficulty === 'hard' ? 'border-red-200 text-red-700' :
                              'border-amber-200 text-amber-700'
                            }>
                              {question.difficulty === 'easy' ? 'Mudah' :
                               question.difficulty === 'hard' ? 'Sulit' : 'Sedang'}
                            </Badge>
                          </div>
                          <p className="text-sm text-slate-500 mb-2">Topik: {question.topic}</p>
                          <p className="text-slate-900 mb-3">{question.question_text}</p>
                          <div className="grid grid-cols-2 gap-2">
                            {question.options.map((opt, i) => (
                              <div 
                                key={i} 
                                className={`text-sm p-2 rounded ${
                                  i === question.correct_answer 
                                    ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' 
                                    : 'bg-slate-50 text-slate-600'
                                }`}
                              >
                                {String.fromCharCode(65 + i)}. {opt}
                              </div>
                            ))}
                          </div>
                        </div>
                        <Button 
                          variant="ghost" 
                          size="icon"
                          onClick={() => handleDeleteQuestion(question.id)}
                          className="text-red-600 hover:text-red-700 hover:bg-red-50"
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </Layout>
  );
};

export default TeacherContentPage;
