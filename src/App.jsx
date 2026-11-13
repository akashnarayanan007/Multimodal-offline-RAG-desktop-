import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Send, Upload, Activity, File, Server, Plus, Volume2 } from 'lucide-react';

export default function App() {
  const [fastApiPort, setFastApiPort] = useState(null);
  const [healthStatus, setHealthStatus] = useState(null); // 'checking', 'ok', 'error'
  const [healthDetails, setHealthDetails] = useState({});
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [chatId, setChatId] = useState(() => Date.now().toString());
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    // Scroll to bottom when messages change
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    async function init() {
      try {
        if (window.electronAPI) {
          const port = await window.electronAPI.getFastApiPort();
          setFastApiPort(port);
        } else {
          // Fallback for browser dev mode
          setFastApiPort(8000);
        }
      } catch (err) {
        console.error("Failed to get FastAPI port:", err);
        setFastApiPort(8000);
      }
    }
    init();
  }, []);

  useEffect(() => {
    if (fastApiPort) {
      checkHealth();
    }
  }, [fastApiPort]);

  const getBaseUrl = () => `http://127.0.0.1:${fastApiPort}`;

  const checkHealth = async () => {
    setHealthStatus('checking');
    try {
      const res = await axios.get(`${getBaseUrl()}/health`);
      if (res.data.status === 'ok') {
        setHealthStatus('ok');
      } else {
        setHealthStatus('error');
      }
      setHealthDetails(res.data);
    } catch (err) {
      console.error(err);
      setHealthStatus('error');
      setHealthDetails({ ollama: false, message: 'Could not reach backend API.' });
    }
  };

  const handleSend = async () => {
    if (!inputValue.trim()) return;
    
    const userMessage = inputValue;
    setInputValue('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setIsTyping(true);

    try {
      const res = await fetch(`${getBaseUrl()}/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ question: userMessage, chat_id: chatId })
      });

      if (!res.ok) throw new Error('Network response was not ok');

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      
      setMessages(prev => [...prev, { role: 'assistant', content: '' }]);

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        
        const chunk = decoder.decode(value, { stream: true });
        
        setMessages(prev => {
          const newMessages = [...prev];
          const lastMsg = newMessages[newMessages.length - 1];
          lastMsg.content += chunk;
          return newMessages;
        });
      }
      // Parse __SOURCES__ marker from the streamed content
      setMessages(prev => {
        const newMessages = [...prev];
        const lastMsg = newMessages[newMessages.length - 1];
        const marker = "__SOURCES__";
        const idx = lastMsg.content.indexOf(marker);
        if (idx !== -1) {
          try {
            lastMsg.sources = JSON.parse(lastMsg.content.slice(idx + marker.length));
          } catch (e) {
            console.error('Failed to parse sources:', e);
          }
          lastMsg.content = lastMsg.content.slice(0, idx);
        }
        return newMessages;
      });
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I encountered an error answering your question.' }]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);
    formData.append('chat_id', chatId);

    setMessages(prev => [...prev, { role: 'assistant', content: `Processing file: ${file.name}...` }]);

    try {
      const res = await axios.post(`${getBaseUrl()}/ingest`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setMessages(prev => {
        const newMsgs = [...prev];
        newMsgs[newMsgs.length - 1].content = `Successfully ingested ${file.name}.`;
        return newMsgs;
      });
    } catch (err) {
      console.error(err);
      setMessages(prev => {
        const newMsgs = [...prev];
        newMsgs[newMsgs.length - 1].content = `Error ingesting ${file.name}: ${err.message}`;
        return newMsgs;
      });
    }
    
    // Reset file input
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const playTTS = async (text) => {
    try {
      const res = await fetch(`${getBaseUrl()}/tts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: text })
      });
      const blob = await res.blob();
      new Audio(URL.createObjectURL(blob)).play();
    } catch (err) {
      console.error('TTS playback failed:', err);
    }
  };

  const openEvidence = async (source) => {
    if (window.electronAPI?.openEvidence) {
      const result = await window.electronAPI.openEvidence(source);
      if (result.status === 'error') {
        alert(`Could not open evidence: ${result.message}`);
      }
    } else {
      alert(`Evidence: ${source.source_file}${source.page ? ' p.' + source.page : ''}${source.start_time != null ? ' @' + source.start_time + 's' : ''}`);
    }
  };

  const renderHealthCheck = () => {
    return (
      <div className="health-overlay">
        <div className="health-card">
          <Activity size={48} color="var(--error)" style={{ marginBottom: '1rem' }} />
          <h2 className="health-title">Services Offline</h2>
          <p className="health-message">
            {healthDetails.message || "Please ensure your local Ollama AI engine is running to continue."}
          </p>
          
          <div className="health-status-list">
            <div className="health-status-item">
              <div className={`status-dot ${healthDetails.ollama ? 'ok' : 'error'}`}></div>
              <Server size={16} style={{ marginRight: '0.5rem' }} />
              <span>Ollama Engine</span>
            </div>
          </div>

          <p className="health-message" style={{ fontSize: '0.85rem', marginBottom: '1.5rem' }}>
            To use this offline application, open your terminal and run: <code style={{ background: 'var(--bg-primary)', padding: '0.2rem 0.5rem', borderRadius: '4px' }}>ollama run llama3.2:3b</code> (or your preferred local model).
          </p>
          
          <button 
            className="retry-button" 
            onClick={checkHealth}
            disabled={healthStatus === 'checking'}
          >
            {healthStatus === 'checking' ? 'Checking...' : 'Retry Connection'}
          </button>
        </div>
      </div>
    );
  };

  return (
    <div className="app-container">
      {healthStatus === 'error' && renderHealthCheck()}
      
      <div className="chat-container">
        <div className="header">
          <div className="header-title">
            <Activity color="var(--success)" size={24} />
            <span>RAG Assistant</span>
          </div>
          
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <button className="upload-btn" onClick={() => {
              setMessages([]);
              setChatId(Date.now().toString());
            }} style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>
              <Plus size={18} />
              <span>New Chat</span>
            </button>
            
            <input 
              type="file" 
              ref={fileInputRef} 
              style={{ display: 'none' }} 
              onChange={handleFileUpload}
            />
            <button className="upload-btn" onClick={() => fileInputRef.current?.click()}>
              <Upload size={18} />
              <span>Upload Document</span>
            </button>
          </div>
        </div>

        <div className="messages-list">
          {messages.length === 0 ? (
            <div style={{ margin: 'auto', color: 'var(--text-secondary)', textAlign: 'center' }}>
              <File size={48} style={{ marginBottom: '1rem', opacity: 0.5 }} />
              <p>Upload a document or ask a question to get started.</p>
            </div>
          ) : (
            messages.map((msg, idx) => (
              <div key={idx} className={`message ${msg.role}`}>
                <div className="message-content">{msg.content}</div>
                {msg.role === 'assistant' && msg.content && !msg.content.startsWith('Processing file:') && !msg.content.startsWith('Successfully ingested') && !msg.content.startsWith('Error ingesting') && (
                  <button className="listen-btn" onClick={() => playTTS(msg.content)} title="Listen">
                    <Volume2 size={14} />
                    <span>Listen</span>
                  </button>
                )}
                {msg.sources && msg.sources.length > 0 && (
                  <div className="evidence-row">
                    {msg.sources.map((s, i) => (
                      <button key={i} className="evidence-chip" onClick={() => openEvidence(s)}>
                        📄 {s.source_file}
                        {s.page != null && ` p.${s.page}`}
                        {s.slide_number != null && ` slide ${s.slide_number}`}
                        {s.sheet_name != null && ` ${s.sheet_name}`}
                        {s.start_time != null && ` @${s.start_time}s`}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
          {isTyping && (
            <div className="message assistant" style={{ opacity: 0.7 }}>
              Generating response...
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="input-container">
          <input
            type="text"
            className="chat-input"
            placeholder="Ask a question about your documents..."
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') handleSend();
            }}
            disabled={healthStatus !== 'ok'}
          />
          <button 
            className="send-btn" 
            onClick={handleSend}
            disabled={!inputValue.trim() || healthStatus !== 'ok' || isTyping}
          >
            <Send size={20} />
          </button>
        </div>
      </div>
    </div>
  );
}
