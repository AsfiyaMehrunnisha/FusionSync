import { useState } from 'react'
import './index.css'
import ChatInterface from './components/ChatInterface'
import SQLPreview from './components/SQLPreview'
import MetadataVisualizer from './components/MetadataVisualizer'
import DataGrid from './components/DataGrid'
import TemplateBuilder from './components/TemplateBuilder'
import Settings from './components/Settings'

function App() {
  const [activeTab, setActiveTab] = useState('sql'); // 'sql' or 'template'
  const [queryResult, setQueryResult] = useState(null);
  const [chatHistory, setChatHistory] = useState([
    { role: 'assistant', text: 'Hello. I am your Oracle Fusion AI Assistant. How can I help you query the ERP data today?' }
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const [showSettings, setShowSettings] = useState(false);

  const handlePromptSubmit = async (prompt) => {
    setIsLoading(true);
    setChatHistory(prev => [...prev, { role: 'user', text: prompt }]);
    setQueryResult(null); // Clear previous result on new prompt
    
    try {
      const res = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt })
      });
      const data = await res.json();
      
      if (data.is_conversational || !data.generated_sql) {
        // Greeting, thanks, or empty SQL → show as chat reply only
        const reply = data.chat_reply ||
          data.business_understanding ||
          "I'm here to help! Ask me about Oracle Fusion data.";
        setChatHistory(prev => [...prev, { role: 'assistant', text: reply }]);
      } else {
        setChatHistory(prev => [...prev, { role: 'assistant', text: 'I have generated the SQL based on your request. Scroll right to see the query and live data.' }]);
        setQueryResult(data);
      }
    } catch (error) {
      console.error("Error connecting to backend:", error);
      setChatHistory(prev => [...prev, { role: 'assistant', text: 'Sorry, I encountered an error communicating with the server.' }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      {/* Navbar / Tabs */}
      <div style={{ padding: '1rem 2rem', background: 'rgba(30, 41, 59, 0.8)', borderBottom: '1px solid rgba(255,255,255,0.1)', display: 'flex', gap: '1rem', alignItems: 'center' }}>
        <button 
          onClick={() => setActiveTab('sql')}
          style={{
            background: activeTab === 'sql' ? 'var(--primary-color)' : 'transparent',
            color: 'white',
            border: 'none',
            padding: '0.5rem 1rem',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: 'bold',
            transition: 'background 0.2s'
          }}
        >
          SQL Assistant
        </button>
        <button 
          onClick={() => setActiveTab('template')}
          style={{
            background: activeTab === 'template' ? 'var(--primary-color)' : 'transparent',
            color: 'white',
            border: 'none',
            padding: '0.5rem 1rem',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: 'bold',
            transition: 'background 0.2s'
          }}
        >
          BI Publisher Template Builder
        </button>
        <div style={{ marginLeft: 'auto' }}>
          <button onClick={() => setShowSettings(true)} style={{ background: 'transparent', color: 'white', border: '1px solid rgba(255,255,255,0.06)', padding: '0.4rem 0.6rem', borderRadius: 6, cursor: 'pointer' }}>Settings</button>
        </div>
      </div>

      {/* Main Content Area */}
      {activeTab === 'sql' ? (
        <div className="app-container" style={{ flex: 1, margin: 0, height: 'calc(100vh - 60px)' }}>
          <div className="left-panel">
            <ChatInterface 
              onSubmit={handlePromptSubmit} 
              isLoading={isLoading} 
              history={chatHistory} 
            />
          </div>
          <div className="right-panel" style={{ overflowY: 'auto' }}>
            {queryResult ? (
              <>
                <SQLPreview result={queryResult} />
                <MetadataVisualizer result={queryResult} />
                <DataGrid generatedSql={queryResult.generated_sql} relatedTables={queryResult.related_tables || []} />
              </>
            ) : (
              <div className="glass-panel" style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', color: 'var(--text-secondary)' }}>
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1" style={{ marginBottom: '1rem' }}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M14 10h4.764a2 2 0 011.789 2.894l-3.5 7A2 2 0 0115.263 21h-4.017c-.163 0-.326-.02-.485-.06L7 20m7-10V5a2 2 0 00-2-2h-.095c-.5 0-.905.405-.905.905 0 .714-.211 1.412-.608 2.006L7 11v9m7-10h-2M7 20H5a2 2 0 01-2-2v-6a2 2 0 012-2h2.5" />
                </svg>
                <h2>Oracle Fusion AI Assistant</h2>
                <p style={{ marginTop: '0.5rem' }}>Ask a question to generate grounded SQL or just say hi!</p>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div style={{ padding: '2rem', flex: 1, overflowY: 'auto' }}>
          <TemplateBuilder />
        </div>
      )}
      {showSettings && <Settings onClose={() => setShowSettings(false)} />}
    </div>
  )
}

export default App
