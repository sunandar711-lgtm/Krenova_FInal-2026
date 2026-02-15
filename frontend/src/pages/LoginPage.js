import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { toast } from 'sonner';
import { GraduationCap, BookOpen, Shield, Eye, EyeOff, Loader2 } from 'lucide-react';
import axios from 'axios';

const SCHOOL_LOGO = "https://customer-assets.emergentagent.com/job_litnum-ai/artifacts/sggt7hp6_Logo%20SMP%201.jfif";
const HERO_IMAGE = "https://images.unsplash.com/photo-1719159381916-062fa9f435a6?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2Njl8MHwxfHNlYXJjaHwxfHxqdW5pb3IlMjBoaWdoJTIwc3R1ZGVudHMlMjBsZWFybmluZyUyMGNsYXNzcm9vbXxlbnwwfHx8fDE3NzExMjk5NDl8MA&ixlib=rb-4.1.0&q=85";

const API_URL = process.env.REACT_APP_BACKEND_URL;

const LoginPage = () => {
  const navigate = useNavigate();
  const { login, register, user, loading: authLoading } = useAuth();
  
  const [activeTab, setActiveTab] = useState('login');
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [seeded, setSeeded] = useState(false);
  
  // Login form
  const [loginEmail, setLoginEmail] = useState('');
  const [loginPassword, setLoginPassword] = useState('');
  
  // Register form
  const [regName, setRegName] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regPassword, setRegPassword] = useState('');
  const [regRole, setRegRole] = useState('student');
  const [regSubject, setRegSubject] = useState('');

  useEffect(() => {
    if (user) {
      redirectToDashboard(user.role);
    }
  }, [user]);

  useEffect(() => {
    // Seed database on first load
    const seedDb = async () => {
      if (!seeded) {
        try {
          await axios.post(`${API_URL}/api/seed`);
          setSeeded(true);
        } catch (error) {
          // Ignore if already seeded
        }
      }
    };
    seedDb();
  }, [seeded]);

  const redirectToDashboard = (role) => {
    switch (role) {
      case 'student':
        navigate('/student');
        break;
      case 'teacher':
        navigate('/teacher');
        break;
      case 'admin':
        navigate('/admin');
        break;
      case 'parent':
        navigate('/parent');
        break;
      default:
        navigate('/');
    }
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    const result = await login(loginEmail, loginPassword);
    
    if (result.success) {
      toast.success(`Selamat datang, ${result.user.name}!`);
      redirectToDashboard(result.user.role);
    } else {
      toast.error(result.error);
    }
    
    setLoading(false);
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    const userData = {
      name: regName,
      email: regEmail,
      password: regPassword,
      role: regRole,
      subject: regRole === 'teacher' ? regSubject : null
    };
    
    const result = await register(userData);
    
    if (result.success) {
      toast.success('Registrasi berhasil!');
      redirectToDashboard(result.user.role);
    } else {
      toast.error(result.error);
    }
    
    setLoading(false);
  };

  const roleIcons = {
    student: <GraduationCap className="w-5 h-5" />,
    teacher: <BookOpen className="w-5 h-5" />,
    admin: <Shield className="w-5 h-5" />
  };

  if (authLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  return (
    <div className="min-h-screen gradient-hero flex flex-col">
      {/* Header */}
      <header className="p-4 sm:p-6">
        <div className="container-app">
          <div className="flex items-center gap-3">
            <img 
              src={SCHOOL_LOGO} 
              alt="Logo SMP Negeri 1 Balikpapan" 
              className="h-12 w-12 object-contain"
            />
            <div>
              <h1 className="text-xl font-bold text-slate-900">LitNum AI</h1>
              <p className="text-sm text-slate-600">SMP Negeri 1 Balikpapan</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 container-app py-8 sm:py-12">
        <div className="grid lg:grid-cols-2 gap-8 lg:gap-12 items-center">
          {/* Left - Hero Section */}
          <div className="animate-fade-in">
            <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-slate-900 leading-tight mb-4">
              Sistem Pembelajaran{' '}
              <span className="text-gradient">Literasi & Numerasi</span>{' '}
              Berbasis AI
            </h2>
            <p className="text-lg text-slate-600 mb-8">
              Platform pembelajaran adaptif dengan AI yang membantu siswa SMP menguasai 
              kemampuan literasi dan numerasi secara efektif.
            </p>
            
            {/* Features */}
            <div className="grid sm:grid-cols-2 gap-4 mb-8">
              <div className="flex items-start gap-3 p-4 bg-white rounded-xl shadow-soft">
                <div className="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center flex-shrink-0">
                  <GraduationCap className="w-5 h-5 text-indigo-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-slate-900">Pembelajaran Adaptif</h3>
                  <p className="text-sm text-slate-600">AI menyesuaikan materi sesuai kemampuan siswa</p>
                </div>
              </div>
              <div className="flex items-start gap-3 p-4 bg-white rounded-xl shadow-soft">
                <div className="w-10 h-10 rounded-full bg-emerald-100 flex items-center justify-center flex-shrink-0">
                  <BookOpen className="w-5 h-5 text-emerald-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-slate-900">Chatbot AI</h3>
                  <p className="text-sm text-slate-600">Asisten belajar 24/7 untuk membantu siswa</p>
                </div>
              </div>
            </div>

            {/* Demo Accounts */}
            <div className="bg-white/80 backdrop-blur rounded-xl p-4 border border-slate-200">
              <p className="text-sm font-medium text-slate-700 mb-3">Akun Demo:</p>
              <div className="space-y-2 text-sm">
                <div className="flex flex-wrap gap-2">
                  <span className="px-2 py-1 bg-emerald-100 text-emerald-700 rounded">Siswa:</span>
                  <span className="text-slate-600">siswa1@smpn1balikpapan.sch.id / siswa123</span>
                </div>
                <div className="flex flex-wrap gap-2">
                  <span className="px-2 py-1 bg-indigo-100 text-indigo-700 rounded">Guru:</span>
                  <span className="text-slate-600">guru.ipa@smpn1balikpapan.sch.id / guru123</span>
                </div>
                <div className="flex flex-wrap gap-2">
                  <span className="px-2 py-1 bg-amber-100 text-amber-700 rounded">Admin:</span>
                  <span className="text-slate-600">admin@smpn1balikpapan.sch.id / admin123</span>
                </div>
                <div className="flex flex-wrap gap-2">
                  <span className="px-2 py-1 bg-purple-100 text-purple-700 rounded">Orang Tua:</span>
                  <span className="text-slate-600">orangtua1@gmail.com / parent123</span>
                </div>
              </div>
            </div>
          </div>

          {/* Right - Login/Register Card */}
          <div className="animate-fade-in" style={{ animationDelay: '0.2s' }}>
            <Card className="shadow-large border-0">
              <CardHeader className="text-center pb-4">
                <CardTitle className="text-2xl">Masuk ke LitNum AI</CardTitle>
                <CardDescription>
                  Pilih peran Anda dan mulai belajar
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Tabs value={activeTab} onValueChange={setActiveTab}>
                  <TabsList className="grid w-full grid-cols-2 mb-6">
                    <TabsTrigger value="login" data-testid="login-tab">Masuk</TabsTrigger>
                    <TabsTrigger value="register" data-testid="register-tab">Daftar</TabsTrigger>
                  </TabsList>
                  
                  {/* Login Form */}
                  <TabsContent value="login">
                    <form onSubmit={handleLogin} className="space-y-4">
                      <div className="space-y-2">
                        <Label htmlFor="login-email">Email</Label>
                        <Input
                          id="login-email"
                          type="email"
                          placeholder="email@smpn1balikpapan.sch.id"
                          value={loginEmail}
                          onChange={(e) => setLoginEmail(e.target.value)}
                          required
                          data-testid="login-email-input"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="login-password">Password</Label>
                        <div className="relative">
                          <Input
                            id="login-password"
                            type={showPassword ? 'text' : 'password'}
                            placeholder="Masukkan password"
                            value={loginPassword}
                            onChange={(e) => setLoginPassword(e.target.value)}
                            required
                            data-testid="login-password-input"
                          />
                          <button
                            type="button"
                            onClick={() => setShowPassword(!showPassword)}
                            className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                          >
                            {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                          </button>
                        </div>
                      </div>
                      <Button 
                        type="submit" 
                        className="w-full btn-primary"
                        disabled={loading}
                        data-testid="login-submit-button"
                      >
                        {loading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                        Masuk
                      </Button>
                    </form>
                  </TabsContent>
                  
                  {/* Register Form */}
                  <TabsContent value="register">
                    <form onSubmit={handleRegister} className="space-y-4">
                      <div className="space-y-2">
                        <Label htmlFor="reg-name">Nama Lengkap</Label>
                        <Input
                          id="reg-name"
                          type="text"
                          placeholder="Nama lengkap"
                          value={regName}
                          onChange={(e) => setRegName(e.target.value)}
                          required
                          data-testid="register-name-input"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="reg-email">Email</Label>
                        <Input
                          id="reg-email"
                          type="email"
                          placeholder="email@smpn1balikpapan.sch.id"
                          value={regEmail}
                          onChange={(e) => setRegEmail(e.target.value)}
                          required
                          data-testid="register-email-input"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="reg-password">Password</Label>
                        <Input
                          id="reg-password"
                          type="password"
                          placeholder="Minimal 6 karakter"
                          value={regPassword}
                          onChange={(e) => setRegPassword(e.target.value)}
                          required
                          minLength={6}
                          data-testid="register-password-input"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Peran</Label>
                        <Select value={regRole} onValueChange={setRegRole}>
                          <SelectTrigger data-testid="register-role-select">
                            <SelectValue placeholder="Pilih peran" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="student">
                              <div className="flex items-center gap-2">
                                <GraduationCap className="w-4 h-4" />
                                Siswa
                              </div>
                            </SelectItem>
                            <SelectItem value="teacher">
                              <div className="flex items-center gap-2">
                                <BookOpen className="w-4 h-4" />
                                Guru
                              </div>
                            </SelectItem>
                            <SelectItem value="parent">
                              <div className="flex items-center gap-2">
                                <Shield className="w-4 h-4" />
                                Orang Tua
                              </div>
                            </SelectItem>
                          </SelectContent>
                        </Select>
                      </div>
                      
                      {regRole === 'teacher' && (
                        <div className="space-y-2">
                          <Label>Mata Pelajaran</Label>
                          <Select value={regSubject} onValueChange={setRegSubject}>
                            <SelectTrigger data-testid="register-subject-select">
                              <SelectValue placeholder="Pilih mata pelajaran" />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="IPA SMP">IPA SMP</SelectItem>
                              <SelectItem value="Informatika">Informatika</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>
                      )}
                      
                      <Button 
                        type="submit" 
                        className="w-full btn-primary"
                        disabled={loading}
                        data-testid="register-submit-button"
                      >
                        {loading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                        Daftar
                      </Button>
                    </form>
                  </TabsContent>
                </Tabs>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="py-4 text-center text-sm text-slate-600">
        <p>Design By Sunandar Ero, S.Kom</p>
      </footer>
    </div>
  );
};

export default LoginPage;
