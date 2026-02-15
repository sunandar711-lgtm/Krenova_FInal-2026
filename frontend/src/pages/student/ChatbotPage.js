import { useState, useEffect, useRef } from 'react';
import { useParams, Link } from 'react-router-dom';
import Layout from '../../components/Layout';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { ScrollArea } from '../../components/ui/scroll-area';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  ArrowLeft, 
  Send, 
  Bot, 
  User, 
  Loader2,
  Sparkles,
  BookOpen
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const ChatbotPage = () => {
  const { subjectId } = useParams();
  const [subject, setSubject] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    fetchSubjectAndHistory();
  }, [subjectId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const fetchSubjectAndHistory = async () => {
    try {
      setInitialLoading(true);
      
      // Fetch subject info
      const subjectsRes = await axios.get(`${API_URL}/api/subjects`);
      const subj = subjectsRes.data.find(s => s.id === subjectId);
      setSubject(subj);
      
      // Fetch chat history
      const historyRes = await axios.get(`${API_URL}/api/chat/history/${subjectId}`);
      const formattedHistory = historyRes.data.reverse().flatMap(item => [
        { role: 'user', content: item.user_message, timestamp: item.timestamp },
        { role: 'assistant', content: item.ai_response, timestamp: item.timestamp }
      ]);
      setMessages(formattedHistory);
      
      // Add welcome message if no history
      if (formattedHistory.length === 0) {
        setMessages([{
          role: 'assistant',
          content: `Halo! 👋 Saya asisten AI untuk mata pelajaran ${subj?.name || 'ini'}. Saya siap membantu Anda belajar tentang literasi dan numerasi. Apa yang ingin Anda pelajari hari ini?`,
          timestamp: new Date().toISOString()
        }]);
      }
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Gagal memuat data');
    } finally {
      setInitialLoading(false);
    }
  };

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = input.trim();
    setInput('');
    
    // Add user message to chat
    setMessages(prev => [...prev, {
      role: 'user',
      content: userMessage,
      timestamp: new Date().toISOString()
    }]);
    
    setLoading(true);
    
    try {
      const response = await axios.post(`${API_URL}/api/chat`, {
        message: userMessage,
        subject_id: subjectId
      });
      
      // Add AI response
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date().toISOString()
      }]);
    } catch (error) {
      console.error('Error sending message:', error);
      toast.error('Gagal mengirim pesan');
      
      // Add error message
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Maaf, terjadi kesalahan. Silakan coba lagi.',
        timestamp: new Date().toISOString()
      }]);
    } finally {
      setLoading(false);
    }
  };

  const suggestedQuestions = [
    "Apa itu ekosistem?",
    "Jelaskan tentang rantai makanan",
    "Bagaimana cara menghitung rata-rata?",
    "Apa itu algoritma?"
  ];

  const handleSuggestedQuestion = (question) => {
    setInput(question);
  };

  if (initialLoading) {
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
      <div className="container-app py-4 sm:py-6" data-testid="chatbot-page">
        {/* Header */}
        <div className="flex items-center gap-4 mb-4">
          <Link to="/student">
            <Button variant="ghost" size="icon" data-testid="back-button">
              <ArrowLeft className="w-5 h-5" />
            </Button>
          </Link>
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center">
              <Bot className="w-5 h-5 text-indigo-600" />
            </div>
            <div>
              <h1 className="text-lg font-semibold text-slate-900">
                Chatbot AI - {subject?.name}
              </h1>
              <p className="text-sm text-slate-500">Tanyakan apapun tentang materi pelajaran</p>
            </div>
          </div>
        </div>

        {/* Chat Container */}
        <Card className="h-[calc(100vh-240px)] min-h-[400px] flex flex-col">
          {/* Messages Area */}
          <ScrollArea className="flex-1 p-4">
            <div className="space-y-4">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} animate-fade-in`}
                >
                  <div className={`flex items-start gap-2 max-w-[85%] ${message.role === 'user' ? 'flex-row-reverse' : ''}`}>
                    <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                      message.role === 'user' ? 'bg-indigo-600' : 'bg-emerald-100'
                    }`}>
                      {message.role === 'user' ? (
                        <User className="w-4 h-4 text-white" />
                      ) : (
                        <Bot className="w-4 h-4 text-emerald-600" />
                      )}
                    </div>
                    <div className={message.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-ai'}>
                      <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                    </div>
                  </div>
                </div>
              ))}
              
              {loading && (
                <div className="flex justify-start animate-fade-in">
                  <div className="flex items-start gap-2">
                    <div className="w-8 h-8 rounded-full bg-emerald-100 flex items-center justify-center">
                      <Bot className="w-4 h-4 text-emerald-600" />
                    </div>
                    <div className="chat-bubble-ai">
                      <div className="flex items-center gap-2">
                        <Loader2 className="w-4 h-4 animate-spin text-indigo-600" />
                        <span className="text-sm text-slate-500">Sedang mengetik...</span>
                      </div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>
          </ScrollArea>

          {/* Suggested Questions */}
          {messages.length <= 1 && (
            <div className="px-4 pb-2">
              <p className="text-xs text-slate-500 mb-2">Pertanyaan yang disarankan:</p>
              <div className="flex flex-wrap gap-2">
                {suggestedQuestions.map((q, i) => (
                  <button
                    key={i}
                    onClick={() => handleSuggestedQuestion(q)}
                    className="px-3 py-1.5 text-xs bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-full transition-colors"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Input Area */}
          <CardContent className="border-t p-4">
            <form onSubmit={sendMessage} className="flex gap-2">
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ketik pertanyaan Anda..."
                disabled={loading}
                className="flex-1"
                data-testid="chat-input"
              />
              <Button 
                type="submit" 
                disabled={!input.trim() || loading}
                className="btn-primary"
                data-testid="send-button"
              >
                {loading ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <Send className="w-4 h-4" />
                )}
              </Button>
            </form>
          </CardContent>
        </Card>

        {/* Tips */}
        <div className="mt-4 p-4 bg-indigo-50 rounded-xl">
          <div className="flex items-start gap-3">
            <Sparkles className="w-5 h-5 text-indigo-600 flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-sm font-medium text-indigo-900">Tips Belajar dengan AI</p>
              <p className="text-xs text-indigo-700 mt-1">
                Tanyakan konsep yang belum Anda pahami, minta contoh soal, atau diskusikan materi pelajaran. 
                Berinteraksi minimal 3 kali untuk membuka akses ke asesmen utama.
              </p>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default ChatbotPage;
