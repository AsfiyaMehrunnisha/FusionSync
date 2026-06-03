import React, { useState } from 'react';

const TemplateBuilder = () => {
  const [xmlData, setXmlData] = useState('');
  const [description, setDescription] = useState('');
  const [templateType, setTemplateType] = useState('RTF');
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleGenerate = async () => {
    if (!xmlData.trim() || !description.trim()) {
      setError('Please provide both XML data and a layout description.');
      return;
    }
    setError(null);
    setIsLoading(true);
    setResult(null);

    try {
      const res = await fetch('http://localhost:8000/api/template/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ xml_data: xmlData, description, template_type: templateType })
      });
      
      const data = await res.json();
      if (data.success) {
        setResult(data);
      } else {
        setError(data.error_message || 'Failed to generate template.');
      }
    } catch (err) {
      console.error(err);
      setError('Error communicating with the backend server.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownload = () => {
    if (!result) return;
    
    const blob = new Blob([result.generated_code], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `report_template${result.file_extension}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', gap: '1rem' }}>
      <div className="glass-panel" style={{ padding: '1.5rem' }}>
        <h2 style={{ marginBottom: '1rem' }}>BI Publisher Template Builder</h2>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem', fontSize: '0.9rem' }}>
          Paste your Oracle BI Publisher Data Model XML and describe how you want the report to look. 
          The AI will generate the required tags and boilerplate structure for you to download.
        </p>

        {error && (
          <div style={{ padding: '1rem', background: 'rgba(239, 68, 68, 0.1)', color: '#ef4444', borderRadius: '8px', marginBottom: '1rem' }}>
            {error}
          </div>
        )}

        <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
          <div style={{ flex: 1 }}>
            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 'bold' }}>XML Data Model Output</label>
            <textarea 
              value={xmlData}
              onChange={(e) => setXmlData(e.target.value)}
              placeholder="<DATA_DS>&#10;  <G_1>&#10;    <INVOICE_NUM>INV-100</INVOICE_NUM>&#10;..."
              style={{ width: '100%', height: '200px', resize: 'vertical' }}
              className="chat-input"
            />
          </div>
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 'bold' }}>Layout Description</label>
            <textarea 
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Create a tabular layout showing Invoice Number, Date, and Amount. Group by Supplier Name."
              style={{ width: '100%', height: '200px', resize: 'vertical' }}
              className="chat-input"
            />
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <label style={{ fontWeight: 'bold' }}>Template Format:</label>
            <select 
              value={templateType} 
              onChange={(e) => setTemplateType(e.target.value)}
              className="chat-input"
              style={{ width: 'auto', padding: '0.5rem' }}
            >
              <option value="RTF">RTF (.rtf)</option>
              <option value="XLS">Excel (.xls)</option>
            </select>
          </div>
          
          <button 
            onClick={handleGenerate} 
            disabled={isLoading}
            className="send-button"
            style={{ width: 'auto', padding: '0.75rem 1.5rem', borderRadius: '8px' }}
          >
            {isLoading ? 'Generating...' : 'Generate Template'}
          </button>
        </div>
      </div>

      {result && (
        <div className="glass-panel" style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3 style={{ margin: 0 }}>Generated Result</h3>
            <button 
              onClick={handleDownload}
              style={{ 
                background: 'var(--primary-color)', 
                color: 'white', 
                border: 'none', 
                padding: '0.5rem 1rem', 
                borderRadius: '6px', 
                cursor: 'pointer',
                fontWeight: 'bold'
              }}
            >
              Download {result.file_extension}
            </button>
          </div>
          
          <div style={{ marginBottom: '1rem', padding: '1rem', background: 'rgba(59, 130, 246, 0.1)', borderRadius: '8px', borderLeft: '4px solid var(--primary-color)' }}>
            <strong>AI Understanding:</strong> <br/>
            {result.understanding}
          </div>

          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 'bold' }}>Raw Code Snippet</label>
          <pre style={{ 
            flex: 1, 
            background: 'rgba(0,0,0,0.2)', 
            padding: '1rem', 
            borderRadius: '8px', 
            overflow: 'auto', 
            margin: 0,
            whiteSpace: 'pre-wrap',
            fontFamily: 'monospace'
          }}>
            {result.generated_code}
          </pre>
        </div>
      )}
    </div>
  );
};

export default TemplateBuilder;
