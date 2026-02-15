import { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import { useAuth } from '../../contexts/AuthContext';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Progress } from '../../components/ui/progress';
import { Badge } from '../../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  Trophy, 
  Star,
  Medal,
  Target,
  Zap,
  Crown,
  Award,
  TrendingUp,
  Loader2
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const GamificationPage = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [badges, setBadges] = useState([]);
  const [allBadges, setAllBadges] = useState([]);
  const [leaderboard, setLeaderboard] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [statsRes, badgesRes, allBadgesRes, leaderboardRes] = await Promise.all([
        axios.get(`${API_URL}/api/gamification/stats`),
        axios.get(`${API_URL}/api/gamification/badges`),
        axios.get(`${API_URL}/api/gamification/all-badges`),
        axios.get(`${API_URL}/api/gamification/leaderboard?limit=20`)
      ]);
      
      setStats(statsRes.data);
      setBadges(badgesRes.data);
      setAllBadges(allBadgesRes.data);
      setLeaderboard(leaderboardRes.data);
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Gagal memuat data gamifikasi');
    } finally {
      setLoading(false);
    }
  };

  const earnedBadgeIds = badges.map(b => b.badge_id);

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
      <div className="container-app py-6 sm:py-8" data-testid="gamification-page">
        <h1 className="text-2xl font-bold text-slate-900 mb-2">Pencapaian & Leaderboard</h1>
        <p className="text-slate-600 mb-6">Lihat progress, badge, dan peringkat Anda</p>

        {/* Level & XP Card */}
        <Card className="mb-6 bg-gradient-to-br from-indigo-500 to-purple-600 text-white">
          <CardContent className="p-6">
            <div className="flex flex-col sm:flex-row items-center gap-6">
              <div className="w-24 h-24 rounded-full bg-white/20 flex items-center justify-center">
                <span className="text-4xl font-bold">{stats?.level || 1}</span>
              </div>
              <div className="flex-1 text-center sm:text-left">
                <h2 className="text-2xl font-bold mb-1">{user?.name}</h2>
                <p className="text-white/80 mb-3">Level {stats?.level || 1} Learner</p>
                <div className="max-w-md">
                  <div className="flex justify-between text-sm mb-1">
                    <span>XP Progress</span>
                    <span>{stats?.xp_progress || 0}/100 XP</span>
                  </div>
                  <Progress value={stats?.xp_progress || 0} className="h-3 bg-white/20" />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4 text-center">
                <div className="p-3 bg-white/10 rounded-xl">
                  <p className="text-3xl font-bold">{stats?.xp || 0}</p>
                  <p className="text-sm text-white/80">Total XP</p>
                </div>
                <div className="p-3 bg-white/10 rounded-xl">
                  <p className="text-3xl font-bold">#{stats?.rank || '-'}</p>
                  <p className="text-sm text-white/80">Peringkat</p>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Tabs defaultValue="badges" className="space-y-4">
          <TabsList>
            <TabsTrigger value="badges" data-testid="tab-badges">
              <Award className="w-4 h-4 mr-2" />
              Badge ({badges.length}/{allBadges.length})
            </TabsTrigger>
            <TabsTrigger value="leaderboard" data-testid="tab-leaderboard">
              <Trophy className="w-4 h-4 mr-2" />
              Leaderboard
            </TabsTrigger>
          </TabsList>

          {/* Badges Tab */}
          <TabsContent value="badges">
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
              {allBadges.map((badge) => {
                const isEarned = earnedBadgeIds.includes(badge.badge_id);
                const earnedBadge = badges.find(b => b.badge_id === badge.badge_id);
                
                return (
                  <Card 
                    key={badge.badge_id} 
                    className={`card-base text-center transition-all ${
                      isEarned ? 'ring-2 ring-amber-400' : 'opacity-60 grayscale'
                    }`}
                  >
                    <CardContent className="p-4">
                      <div className={`text-5xl mb-3 ${isEarned ? '' : 'opacity-30'}`}>
                        {badge.icon}
                      </div>
                      <h3 className="font-semibold text-slate-900 mb-1">{badge.name}</h3>
                      <p className="text-xs text-slate-500 mb-2">{badge.description}</p>
                      <Badge className={isEarned ? 'bg-amber-100 text-amber-700' : 'bg-slate-100 text-slate-500'}>
                        +{badge.xp} XP
                      </Badge>
                      {isEarned && earnedBadge && (
                        <p className="text-xs text-emerald-600 mt-2">
                          Diraih: {new Date(earnedBadge.earned_at).toLocaleDateString('id-ID')}
                        </p>
                      )}
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          </TabsContent>

          {/* Leaderboard Tab */}
          <TabsContent value="leaderboard">
            <Card className="card-base">
              <CardHeader>
                <CardTitle className="text-lg flex items-center gap-2">
                  <Trophy className="w-5 h-5 text-amber-500" />
                  Top 20 Siswa
                </CardTitle>
                <CardDescription>Berdasarkan total XP yang diperoleh</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {leaderboard.map((student, index) => {
                    const isCurrentUser = student.student_id === user?.id;
                    const rankIcon = index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : null;
                    
                    return (
                      <div 
                        key={student.student_id}
                        className={`flex items-center gap-4 p-3 rounded-xl transition-all ${
                          isCurrentUser ? 'bg-indigo-50 ring-2 ring-indigo-300' : 'bg-slate-50 hover:bg-slate-100'
                        }`}
                      >
                        <div className="w-10 text-center">
                          {rankIcon ? (
                            <span className="text-2xl">{rankIcon}</span>
                          ) : (
                            <span className="text-lg font-bold text-slate-400">#{student.rank}</span>
                          )}
                        </div>
                        <div className="flex-1">
                          <p className={`font-medium ${isCurrentUser ? 'text-indigo-700' : 'text-slate-900'}`}>
                            {student.name}
                            {isCurrentUser && <span className="text-xs ml-2">(Anda)</span>}
                          </p>
                          <p className="text-xs text-slate-500">Level {student.level}</p>
                        </div>
                        <div className="text-right">
                          <p className="font-bold text-slate-900">{student.xp} XP</p>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </Layout>
  );
};

export default GamificationPage;
