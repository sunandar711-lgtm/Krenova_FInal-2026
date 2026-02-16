import { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../../components/ui/table';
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
  Users, 
  BookOpen, 
  FileText, 
  Target, 
  AlertTriangle,
  Plus,
  Trash2,
  RefreshCw,
  GraduationCap,
  Shield,
  Loader2,
  Key,
  Edit,
  UserPlus
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Daftar kelas yang tersedia
const KELAS_OPTIONS = ['7.6', '7.7', '7.8', '7.9', '7.10', '7.11'];

const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [userDialogOpen, setUserDialogOpen] = useState(false);
  const [passwordDialogOpen, setPasswordDialogOpen] = useState(false);
  const [selectedUser, setSelectedUser] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [filterRole, setFilterRole] = useState('all');
  
  const [userForm, setUserForm] = useState({
    name: '',
    email: '',
    password: '',
    role: 'student',
    subject: '',
    kelas: ''
  });
  
  const [newPassword, setNewPassword] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [statsRes, usersRes, subjectsRes] = await Promise.all([
        axios.get(`${API_URL}/api/admin/stats`),
        axios.get(`${API_URL}/api/admin/users`),
        axios.get(`${API_URL}/api/subjects`)
      ]);
      setStats(statsRes.data);
      setUsers(usersRes.data);
      setSubjects(subjectsRes.data);
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Gagal memuat data');
    } finally {
      setLoading(false);
    }
  };

  const handleAddUser = async () => {
    if (!userForm.name || !userForm.email || !userForm.password) {
      toast.error('Lengkapi semua field yang diperlukan');
      return;
    }
    
    // Validasi kelas untuk siswa
    if (userForm.role === 'student' && !userForm.kelas) {
      toast.error('Pilih kelas untuk siswa');
      return;
    }
    
    setSubmitting(true);
    try {
      await axios.post(`${API_URL}/api/auth/register`, userForm);
      toast.success('User berhasil ditambahkan');
      setUserDialogOpen(false);
      setUserForm({ name: '', email: '', password: '', role: 'student', subject: '', kelas: '' });
      fetchData();
    } catch (error) {
      console.error('Error adding user:', error);
      toast.error(error.response?.data?.detail || 'Gagal menambahkan user');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteUser = async (userId, userName) => {
    if (!window.confirm(`Yakin ingin menghapus user "${userName}"?`)) return;
    
    try {
      await axios.delete(`${API_URL}/api/admin/users/${userId}`);
      toast.success('User berhasil dihapus');
      fetchData();
    } catch (error) {
      console.error('Error deleting user:', error);
      toast.error('Gagal menghapus user');
    }
  };

  const handleChangePassword = async () => {
    if (!newPassword || newPassword.length < 6) {
      toast.error('Password minimal 6 karakter');
      return;
    }
    
    setSubmitting(true);
    try {
      await axios.put(`${API_URL}/api/admin/users/${selectedUser.id}/password`, {
        new_password: newPassword
      });
      toast.success(`Password ${selectedUser.name} berhasil diubah`);
      setPasswordDialogOpen(false);
      setNewPassword('');
      setSelectedUser(null);
    } catch (error) {
      console.error('Error changing password:', error);
      toast.error('Gagal mengubah password');
    } finally {
      setSubmitting(false);
    }
  };

  const openPasswordDialog = (user) => {
    setSelectedUser(user);
    setNewPassword('');
    setPasswordDialogOpen(true);
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('id-ID', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    });
  };

  const getRoleIcon = (role) => {
    switch (role) {
      case 'student':
        return <GraduationCap className="w-4 h-4" />;
      case 'teacher':
        return <BookOpen className="w-4 h-4" />;
      case 'admin':
        return <Shield className="w-4 h-4" />;
      case 'parent':
        return <Users className="w-4 h-4" />;
      default:
        return <Users className="w-4 h-4" />;
    }
  };

  const getRoleBadgeColor = (role) => {
    switch (role) {
      case 'student':
        return 'bg-emerald-100 text-emerald-700';
      case 'teacher':
        return 'bg-indigo-100 text-indigo-700';
      case 'admin':
        return 'bg-amber-100 text-amber-700';
      case 'parent':
        return 'bg-purple-100 text-purple-700';
      default:
        return 'bg-slate-100 text-slate-700';
    }
  };

  const getRoleLabel = (role) => {
    switch (role) {
      case 'student': return 'Siswa';
      case 'teacher': return 'Guru';
      case 'admin': return 'Admin';
      case 'parent': return 'Orang Tua';
      default: return role;
    }
  };

  const filteredUsers = filterRole === 'all' 
    ? users 
    : users.filter(u => u.role === filterRole);

  if (loading && !stats) {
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
      <div className="container-app py-6 sm:py-8" data-testid="admin-dashboard">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Dashboard Admin</h1>
            <p className="text-slate-600">Kelola sistem pembelajaran</p>
          </div>
          <Button variant="outline" onClick={fetchData} data-testid="refresh-button">
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh
          </Button>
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
                  <p className="text-2xl font-bold text-slate-900">{stats?.users?.total || 0}</p>
                  <p className="text-xs text-slate-500">Total Pengguna</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-emerald-100 flex items-center justify-center">
                  <GraduationCap className="w-5 h-5 text-emerald-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">{stats?.users?.students || 0}</p>
                  <p className="text-xs text-slate-500">Siswa</p>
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
                  <p className="text-2xl font-bold text-slate-900">{stats?.users?.teachers || 0}</p>
                  <p className="text-xs text-slate-500">Guru</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card className="card-base">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-amber-100 flex items-center justify-center">
                  <Target className="w-5 h-5 text-amber-600" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-slate-900">{stats?.activity?.assessments || 0}</p>
                  <p className="text-xs text-slate-500">Asesmen Selesai</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Content Stats */}
        <div className="grid md:grid-cols-3 gap-4 mb-6">
          <Card className="card-base">
            <CardContent className="p-4 flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-500">Mata Pelajaran</p>
                <p className="text-2xl font-bold text-slate-900">{stats?.content?.subjects || 0}</p>
              </div>
              <BookOpen className="w-8 h-8 text-indigo-200" />
            </CardContent>
          </Card>
          <Card className="card-base">
            <CardContent className="p-4 flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-500">Bank Soal</p>
                <p className="text-2xl font-bold text-slate-900">{stats?.content?.questions || 0}</p>
              </div>
              <FileText className="w-8 h-8 text-emerald-200" />
            </CardContent>
          </Card>
          <Card className="card-base">
            <CardContent className="p-4 flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-500">Pelanggaran Integritas</p>
                <p className="text-2xl font-bold text-red-600">{stats?.activity?.integrity_issues || 0}</p>
              </div>
              <AlertTriangle className="w-8 h-8 text-red-200" />
            </CardContent>
          </Card>
        </div>

        {/* Tabs */}
        <Tabs defaultValue="users" className="space-y-4">
          <TabsList>
            <TabsTrigger value="users" data-testid="tab-users">
              <Users className="w-4 h-4 mr-2" />
              Pengguna
            </TabsTrigger>
            <TabsTrigger value="subjects" data-testid="tab-subjects">
              <BookOpen className="w-4 h-4 mr-2" />
              Mata Pelajaran
            </TabsTrigger>
          </TabsList>

          {/* Users Tab */}
          <TabsContent value="users">
            <Card className="card-base">
              <CardHeader className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <CardTitle className="text-lg">Daftar Pengguna</CardTitle>
                  <CardDescription>Kelola siswa, guru, orang tua, dan admin</CardDescription>
                </div>
                <div className="flex flex-wrap gap-2">
                  {/* Filter by Role */}
                  <Select value={filterRole} onValueChange={setFilterRole}>
                    <SelectTrigger className="w-[140px]" data-testid="filter-role-select">
                      <SelectValue placeholder="Filter" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="all">Semua</SelectItem>
                      <SelectItem value="student">Siswa</SelectItem>
                      <SelectItem value="teacher">Guru</SelectItem>
                      <SelectItem value="parent">Orang Tua</SelectItem>
                      <SelectItem value="admin">Admin</SelectItem>
                    </SelectContent>
                  </Select>
                  
                  {/* Add User Dialog */}
                  <Dialog open={userDialogOpen} onOpenChange={setUserDialogOpen}>
                    <DialogTrigger asChild>
                      <Button className="btn-primary" data-testid="add-user-button">
                        <UserPlus className="w-4 h-4 mr-2" />
                        Tambah User
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="max-w-md">
                      <DialogHeader>
                        <DialogTitle>Tambah User Baru</DialogTitle>
                        <DialogDescription>
                          Tambahkan siswa, guru, orang tua, atau admin baru
                        </DialogDescription>
                      </DialogHeader>
                      <div className="space-y-4 py-4">
                        <div className="space-y-2">
                          <Label>Nama Lengkap</Label>
                          <Input
                            value={userForm.name}
                            onChange={(e) => setUserForm({ ...userForm, name: e.target.value })}
                            placeholder="Nama lengkap"
                            data-testid="user-name-input"
                          />
                        </div>
                        <div className="space-y-2">
                          <Label>Email</Label>
                          <Input
                            type="email"
                            value={userForm.email}
                            onChange={(e) => setUserForm({ ...userForm, email: e.target.value })}
                            placeholder="email@smpn1balikpapan.sch.id"
                            data-testid="user-email-input"
                          />
                        </div>
                        <div className="space-y-2">
                          <Label>Password</Label>
                          <Input
                            type="password"
                            value={userForm.password}
                            onChange={(e) => setUserForm({ ...userForm, password: e.target.value })}
                            placeholder="Minimal 6 karakter"
                            data-testid="user-password-input"
                          />
                        </div>
                        <div className="space-y-2">
                          <Label>Peran</Label>
                          <Select 
                            value={userForm.role} 
                            onValueChange={(value) => setUserForm({ ...userForm, role: value })}
                          >
                            <SelectTrigger data-testid="user-role-select">
                              <SelectValue />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="student">Siswa</SelectItem>
                              <SelectItem value="teacher">Guru</SelectItem>
                              <SelectItem value="parent">Orang Tua</SelectItem>
                              <SelectItem value="admin">Admin</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>
                        
                        {/* Kelas untuk Siswa */}
                        {userForm.role === 'student' && (
                          <div className="space-y-2">
                            <Label>Kelas</Label>
                            <Select 
                              value={userForm.kelas} 
                              onValueChange={(value) => setUserForm({ ...userForm, kelas: value })}
                            >
                              <SelectTrigger data-testid="user-kelas-select">
                                <SelectValue placeholder="Pilih kelas" />
                              </SelectTrigger>
                              <SelectContent>
                                {KELAS_OPTIONS.map((kelas) => (
                                  <SelectItem key={kelas} value={kelas}>
                                    Kelas {kelas}
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                          </div>
                        )}
                        
                        {/* Mata Pelajaran untuk Guru */}
                        {userForm.role === 'teacher' && (
                          <div className="space-y-2">
                            <Label>Mata Pelajaran</Label>
                            <Select 
                              value={userForm.subject} 
                              onValueChange={(value) => setUserForm({ ...userForm, subject: value })}
                            >
                              <SelectTrigger data-testid="user-subject-select">
                                <SelectValue placeholder="Pilih mata pelajaran" />
                              </SelectTrigger>
                              <SelectContent>
                                {subjects.map(subject => (
                                  <SelectItem key={subject.id} value={subject.name}>
                                    {subject.name}
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                          </div>
                        )}
                      </div>
                      <DialogFooter>
                        <Button variant="outline" onClick={() => setUserDialogOpen(false)}>
                          Batal
                        </Button>
                        <Button onClick={handleAddUser} disabled={submitting} className="btn-primary">
                          {submitting ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                          Simpan
                        </Button>
                      </DialogFooter>
                    </DialogContent>
                  </Dialog>
                </div>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Nama</TableHead>
                        <TableHead>Email</TableHead>
                        <TableHead className="text-center">Peran</TableHead>
                        <TableHead>Kelas/Mapel</TableHead>
                        <TableHead>Terdaftar</TableHead>
                        <TableHead className="text-center">Aksi</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {filteredUsers.map((user) => (
                        <TableRow key={user.id}>
                          <TableCell className="font-medium">{user.name}</TableCell>
                          <TableCell className="text-slate-600">{user.email}</TableCell>
                          <TableCell className="text-center">
                            <Badge className={getRoleBadgeColor(user.role)}>
                              {getRoleIcon(user.role)}
                              <span className="ml-1">{getRoleLabel(user.role)}</span>
                            </Badge>
                          </TableCell>
                          <TableCell className="text-slate-600">
                            {user.kelas ? `Kelas ${user.kelas}` : user.subject || '-'}
                          </TableCell>
                          <TableCell className="text-slate-600">
                            {formatDate(user.created_at)}
                          </TableCell>
                          <TableCell className="text-center">
                            <div className="flex items-center justify-center gap-1">
                              <Button
                                variant="ghost"
                                size="icon"
                                onClick={() => openPasswordDialog(user)}
                                className="text-indigo-600 hover:text-indigo-700 hover:bg-indigo-50"
                                title="Ganti Password"
                              >
                                <Key className="w-4 h-4" />
                              </Button>
                              <Button
                                variant="ghost"
                                size="icon"
                                onClick={() => handleDeleteUser(user.id, user.name)}
                                className="text-red-600 hover:text-red-700 hover:bg-red-50"
                                title="Hapus User"
                              >
                                <Trash2 className="w-4 h-4" />
                              </Button>
                            </div>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>
                
                {filteredUsers.length === 0 && (
                  <div className="text-center py-8 text-slate-500">
                    Tidak ada pengguna dengan filter ini
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Subjects Tab */}
          <TabsContent value="subjects">
            <Card className="card-base">
              <CardHeader>
                <CardTitle className="text-lg">Mata Pelajaran Aktif</CardTitle>
                <CardDescription>Daftar mata pelajaran yang tersedia</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-4">
                  {subjects.map((subject) => (
                    <Card key={subject.id} className="border">
                      <CardContent className="p-4">
                        <div className="flex items-start gap-4">
                          <div className="w-12 h-12 rounded-xl bg-indigo-100 flex items-center justify-center flex-shrink-0">
                            <BookOpen className="w-6 h-6 text-indigo-600" />
                          </div>
                          <div>
                            <h3 className="font-semibold text-slate-900">{subject.name}</h3>
                            <p className="text-sm text-slate-500 mb-2">Kode: {subject.code}</p>
                            <p className="text-sm text-slate-600">{subject.description}</p>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        {/* Change Password Dialog */}
        <Dialog open={passwordDialogOpen} onOpenChange={setPasswordDialogOpen}>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Ganti Password</DialogTitle>
              <DialogDescription>
                Ganti password untuk: <strong>{selectedUser?.name}</strong>
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div className="space-y-2">
                <Label>Password Baru</Label>
                <Input
                  type="password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  placeholder="Minimal 6 karakter"
                  data-testid="new-password-input"
                />
              </div>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={() => setPasswordDialogOpen(false)}>
                Batal
              </Button>
              <Button onClick={handleChangePassword} disabled={submitting} className="btn-primary">
                {submitting ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
                Simpan Password
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>
    </Layout>
  );
};

export default AdminDashboard;
