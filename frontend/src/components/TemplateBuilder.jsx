import React, { useState, useRef, useEffect, useCallback } from 'react';

const API = 'http://localhost:8000/api';

export default function TemplateBuilder() {
  const [xmlData, setXmlData] = useState('');
  const [uploadedFile, setUploadedFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef(null);

  const [description, setDescription] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState(null);
  
  const [templateState, setTemplateState] = useState(null);
  const [chatHistory, setChatHistory] = useState([]);
  const [refineInput, setRefineInput] = useState('');
  const [isRefining, setIsRefining] = useState(false);
  
  // Versions for history
  const [versions, setVersions] = useState([]);
  const [currentVersionIndex, setCurrentVersionIndex] = useState(-1);

  // ── File handling ──────────────────────────────────────────────────────────
  const readFileIntoTextarea = (file) => {
    if (!file) return;
    if (!file.name.toLowerCase().endsWith('.xml')) {
      setError('Please upload a valid .xml file.');
      return;
    }
    setError(null);
    setUploadedFile(file);
    const reader = new FileReader();
    reader.onload = (e) => setXmlData(e.target.result);
    reader.readAsText(file);
  };

  const handleDragOver = useCallback((e) => { e.preventDefault(); setIsDragging(true); }, []);
  const handleDragLeave = useCallback((e) => { e.preventDefault(); setIsDragging(false); }, []);
  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setIsDragging(false);
    readFileIntoTextarea(e.dataTransfer.files[0]);
  }, []);

  const clearFile = () => {
    setUploadedFile(null);
    setXmlData('');
    setTemplateState(null);
    setChatHistory([]);
    setVersions([]);
    setCurrentVersionIndex(-1);
    setError(null);
  };

  // ── Generation ──────────────────────────────────────────────────────────────
  const handleGenerate = async () => {
    if (!xmlData.trim()) {
      setError('Please upload an XML file.'); return;
    }
    if (!description.trim()) {
      setError('Please provide a layout description.'); return;
    }
    setError(null);
    setIsGenerating(true);

    try {
      let res;
      if (uploadedFile) {
        const formData = new FormData();
        formData.append('file', uploadedFile);
        formData.append('description', description);
        res = await fetch(`${API}/template/generate-from-file`, {
          method: 'POST', body: formData,
        });
      } else {
        res = await fetch(`${API}/template/generate`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ xml_data: xmlData, description }),
        });
      }

      const data = await res.json();
      if (data.success) {
        const newState = data.template_state;
        setTemplateState(newState);
        const v = [{ state: newState, message: "Initial Generation" }];
        setVersions(v);
        setCurrentVersionIndex(0);
        setChatHistory([{ role: 'assistant', text: data.understanding || "Template generated successfully. You can chat here to refine it." }]);
      } else {
        setError(data.error_message || 'Generation failed.');
      }
    } catch (err) {
      setError('Cannot reach backend server.');
    } finally {
      setIsGenerating(false);
    }
  };

  // ── Refinement ──────────────────────────────────────────────────────────────
  const handleRefine = async (e) => {
    e.preventDefault();
    if (!refineInput.trim() || !templateState) return;

    const userMessage = refineInput.trim();
    setRefineInput('');
    setChatHistory(prev => [...prev, { role: 'user', text: userMessage }]);
    setIsRefining(true);

    try {
      const res = await fetch(`${API}/template/refine`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          xml_data: xmlData,
          current_state: templateState,
          user_message: userMessage
        }),
      });

      const data = await res.json();
      if (data.success) {
        const newState = data.template_state;
        setTemplateState(newState);
        
        // Push to versions history
        const newVersions = versions.slice(0, currentVersionIndex + 1);
        newVersions.push({ state: newState, message: userMessage });
        setVersions(newVersions);
        setCurrentVersionIndex(newVersions.length - 1);
        
        setChatHistory(prev => [...prev, { role: 'assistant', text: "Template updated." }]);
      } else {
        setChatHistory(prev => [...prev, { role: 'assistant', text: `Failed to update: ${data.error_message}` }]);
      }
    } catch (err) {
      setChatHistory(prev => [...prev, { role: 'assistant', text: 'Error connecting to backend.' }]);
    } finally {
      setIsRefining(false);
    }
  };

  const handleRestoreVersion = (index) => {
    setCurrentVersionIndex(index);
    setTemplateState(versions[index].state);
  };

  // ── Download ────────────────────────────────────────────────────────────────
  const handleDownload = async (format) => {
    try {
      const res = await fetch(`${API}/template/download`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ template_state: templateState, format }),
      });
      if (res.ok) {
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `Report_Template.${format}`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      } else {
        alert("Failed to download.");
      }
    } catch (e) {
      alert("Error downloading file.");
    }
  };

  // ── Visual Editing Handlers ─────────────────────────────────────────────────
  const updateTemplateState = (updater) => {
    const newState = updater(JSON.parse(JSON.stringify(templateState)));
    setTemplateState(newState);
    
    // Auto-save visual edits to version history (debounced in a real app, but immediate here)
    const newVersions = versions.slice(0, currentVersionIndex + 1);
    newVersions.push({ state: newState, message: "Visual Edit" });
    setVersions(newVersions);
    setCurrentVersionIndex(newVersions.length - 1);
  };

  const onColumnWidthChange = (secIdx, colIdx, newWidth) => {
    updateTemplateState(state => {
      state.sections[secIdx].columns[colIdx].width = newWidth + "%";
      return state;
    });
  };

  // ── Render Helpers ──────────────────────────────────────────────────────────
  if (!templateState) {
    return (
      <div style={{ maxWidth: '800px', margin: '0 auto', padding: '2rem' }}>
        <h2 style={{ marginBottom: '1rem' }}>Start New Template</h2>
        {error && <div style={{ color: 'var(--error-color)', background: 'rgba(239, 68, 68, 0.1)', padding: '1rem', borderRadius: 8, marginBottom: '1rem' }}>{error}</div>}
        
        <div 
          onDragOver={handleDragOver} 
          onDragLeave={handleDragLeave} 
          onDrop={handleDrop}
          style={{
            border: isDragging ? '2px dashed var(--accent-color)' : '2px dashed rgba(255,255,255,0.2)',
            padding: '2rem', borderRadius: 12, textAlign: 'center', marginBottom: '1.5rem', background: 'rgba(0,0,0,0.2)'
          }}
        >
          <input type="file" ref={fileInputRef} accept=".xml" onChange={e => readFileIntoTextarea(e.target.files[0])} style={{ display: 'none' }} />
          <button onClick={() => fileInputRef.current?.click()} style={{ padding: '0.6rem 1.2rem', background: 'var(--accent-color)', color: 'white', borderRadius: 6, border: 'none', cursor: 'pointer', marginBottom: '1rem' }}>Upload XML File</button>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>{uploadedFile ? uploadedFile.name : "or drag and drop XML output here"}</p>
        </div>

        <div style={{ marginBottom: '1.5rem' }}>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600 }}>Layout Description</label>
          <textarea 
            value={description} onChange={e => setDescription(e.target.value)}
            placeholder="e.g. Generate a supplier invoice report with a summary table and totals at the bottom."
            style={{ width: '100%', height: '120px', padding: '1rem', borderRadius: 8, background: 'rgba(0,0,0,0.3)', border: '1px solid rgba(255,255,255,0.1)', color: 'white' }}
          />
        </div>

        <button 
          onClick={handleGenerate} disabled={isGenerating}
          style={{ padding: '0.8rem 2rem', background: 'linear-gradient(to right, #3b82f6, #8b5cf6)', color: 'white', borderRadius: 8, border: 'none', fontWeight: 'bold', fontSize: '1rem', cursor: isGenerating ? 'not-allowed' : 'pointer' }}
        >
          {isGenerating ? 'Generating Studio Layout...' : 'Generate Template Studio'}
        </button>
      </div>
    );
  }

  // Live Studio View
  const layout = templateState.layout || {};
  const isLandscape = layout.pageOrientation === 'landscape';
  const themeColor = layout.themeColor || '#1e3a8a';

  return (
    <div style={{ display: 'flex', height: '100%', gap: '1rem' }}>
      {/* LEFT: Versions Sidebar */}
      <div className="glass-panel" style={{ width: '200px', padding: '1rem', display: 'flex', flexDirection: 'column' }}>
        <h3 style={{ fontSize: '1rem', marginBottom: '1rem', paddingBottom: '0.5rem', borderBottom: '1px solid rgba(255,255,255,0.1)' }}>Versions</h3>
        <div style={{ overflowY: 'auto', flex: 1, display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          {versions.map((v, i) => (
            <button 
              key={i} 
              onClick={() => handleRestoreVersion(i)}
              style={{
                padding: '0.6rem', textAlign: 'left', borderRadius: 6, border: '1px solid',
                borderColor: currentVersionIndex === i ? themeColor : 'rgba(255,255,255,0.05)',
                background: currentVersionIndex === i ? `${themeColor}33` : 'transparent',
                color: 'white', cursor: 'pointer', fontSize: '0.85rem'
              }}
            >
              <strong>V{i+1}</strong> <span style={{ color: 'var(--text-secondary)', fontSize: '0.8rem', display: 'block', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{v.message}</span>
            </button>
          ))}
        </div>
      </div>

      {/* CENTER: Live Canvas */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '1rem', overflow: 'hidden' }}>
        <div className="glass-panel" style={{ padding: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ fontWeight: 'bold' }}>Live Preview <span style={{ color: 'var(--text-secondary)', fontSize: '0.8rem', fontWeight: 'normal', marginLeft: '0.5rem' }}>({layout.pageOrientation})</span></div>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <button onClick={() => handleDownload('rtf')} style={{ padding: '0.4rem 0.8rem', background: '#3b82f6', color: 'white', borderRadius: 4, border: 'none', cursor: 'pointer', fontSize: '0.85rem' }}>⬇ RTF</button>
            <button onClick={() => handleDownload('docx')} style={{ padding: '0.4rem 0.8rem', background: '#2563eb', color: 'white', borderRadius: 4, border: 'none', cursor: 'pointer', fontSize: '0.85rem' }}>⬇ DOCX</button>
            <button onClick={() => handleDownload('xlsx')} style={{ padding: '0.4rem 0.8rem', background: '#10b981', color: 'white', borderRadius: 4, border: 'none', cursor: 'pointer', fontSize: '0.85rem' }}>⬇ XLSX</button>
            <button onClick={clearFile} style={{ padding: '0.4rem 0.8rem', background: 'transparent', color: '#ef4444', border: '1px solid #ef4444', borderRadius: 4, cursor: 'pointer', fontSize: '0.85rem', marginLeft: '0.5rem' }}>Reset</button>
          </div>
        </div>

        <div style={{ 
          flex: 1, overflow: 'auto', padding: '2rem', display: 'flex', justifyContent: 'center', background: 'rgba(0,0,0,0.5)', borderRadius: 12 
        }}>
          {/* A4 Paper Simulation */}
          <div style={{ 
            background: 'white', color: 'black',
            width: isLandscape ? '1122px' : '794px', minHeight: isLandscape ? '794px' : '1122px',
            padding: '40px', boxShadow: '0 10px 25px rgba(0,0,0,0.5)',
            fontFamily: layout.fontFamily, fontSize: layout.fontSize,
            position: 'relative'
          }}>
            {/* Header */}
            {templateState.header && (
              <div style={{ borderBottom: `2px solid ${themeColor}`, paddingBottom: '1rem', marginBottom: '2rem', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
                <div>
                  {layout.logo?.enabled && (
                     <div style={{ fontWeight: 'bold', fontSize: '1.2rem', color: themeColor, marginBottom: '0.5rem' }}>[ COMPANY LOGO ]</div>
                  )}
                  <h1 style={{ color: themeColor, margin: 0, fontSize: '1.5rem' }}>{templateState.header.title}</h1>
                  {templateState.header.subtitle && <div style={{ color: '#64748b', fontSize: '0.9rem', marginTop: '0.2rem' }}>{templateState.header.subtitle}</div>}
                </div>
                {templateState.header.showDate && (
                  <div style={{ color: '#64748b', fontSize: '0.8rem' }}>Date: &lt;?xdofx:to_char(sysdate,'DD-MON-YYYY')?&gt;</div>
                )}
              </div>
            )}

            {/* Sections */}
            {templateState.sections?.map((sec, sIdx) => (
              <div key={sIdx} style={{ marginBottom: '2rem' }}>
                {sec.title && <h3 style={{ color: themeColor, fontSize: '1.1rem', marginBottom: '0.8rem' }}>{sec.title}</h3>}
                {sec.type === 'summary' && (
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginBottom: '1rem' }}>
                    {sec.items?.map((item, iIdx) => (
                      <div key={iIdx} style={{ 
                        background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '8px', 
                        padding: '1rem', boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
                      }}>
                        <div style={{ fontSize: '0.85rem', color: '#64748b', fontWeight: 'bold', textTransform: 'uppercase', marginBottom: '0.5rem' }}>{item.label}</div>
                        <div style={{ fontSize: '1.1rem', color: themeColor, fontWeight: 'bold', fontFamily: 'monospace' }}>
                          {item.value}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
                {sec.type === 'table' && (
                  <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                    <thead>
                      <tr>
                        {sec.columns?.map((col, cIdx) => (
                          <th key={cIdx} style={{ 
                            background: themeColor, color: 'white', padding: '8px', 
                            textAlign: col.isTotal ? 'right' : 'left', border: '1px solid #cbd5e1', width: col.width 
                          }}>
                            {col.label}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      <tr>
                        {sec.columns?.map((col, cIdx) => (
                          <td key={cIdx} style={{ 
                            padding: '8px', border: '1px solid #cbd5e1', 
                            textAlign: col.isTotal ? 'right' : 'left', fontWeight: col.bold ? 'bold' : 'normal',
                            color: '#334155', fontSize: '0.9em', background: '#f8fafc'
                          }}>
                            {cIdx === 0 && <span style={{ color: '#a855f7' }}>&lt;?for-each:{sec.groupPath}?&gt;</span>}
                            &lt;?{col.fieldPath}?&gt;
                            {cIdx === sec.columns.length - 1 && <span style={{ color: '#a855f7' }}>&lt;?end for-each?&gt;</span>}
                          </td>
                        ))}
                      </tr>
                      {sec.columns.some(c => c.isTotal) && (
                        <tr>
                          {sec.columns?.map((col, cIdx) => (
                            <td key={cIdx} style={{ padding: '8px', border: '1px solid #cbd5e1', background: '#e2e8f0', fontWeight: 'bold', textAlign: col.isTotal ? 'right' : 'left', color: '#1e293b' }}>
                              {cIdx === 0 ? 'Total' : (col.isTotal ? `<?sum(${col.fieldPath})?>` : '')}
                            </td>
                          ))}
                        </tr>
                      )}
                    </tbody>
                  </table>
                )}
              </div>
            ))}

            {/* Footer */}
            {templateState.footer && (
              <div style={{ position: 'absolute', bottom: '40px', left: '40px', right: '40px', borderTop: '1px solid #cbd5e1', paddingTop: '10px', display: 'flex', justifyContent: 'space-between', color: '#64748b', fontSize: '0.8rem' }}>
                <div>{templateState.footer.text}</div>
                {templateState.footer.showPageNumbers && <div>Page &lt;?fo:page-number?&gt; of &lt;?fo:page-number-citation:xdofo:last-page-sequence?&gt;</div>}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* RIGHT: Chat Refinement */}
      <div className="glass-panel" style={{ width: '320px', display: 'flex', flexDirection: 'column' }}>
        <div style={{ padding: '1rem', borderBottom: '1px solid rgba(255,255,255,0.1)', fontWeight: 'bold' }}>AI Assistant</div>
        <div style={{ flex: 1, overflowY: 'auto', padding: '1rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {chatHistory.map((msg, i) => (
            <div key={i} style={{
              alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
              background: msg.role === 'user' ? 'var(--accent-color)' : 'rgba(255,255,255,0.1)',
              padding: '0.8rem 1rem', borderRadius: 12, maxWidth: '90%',
              fontSize: '0.9rem', lineHeight: 1.4
            }}>
              {msg.text}
            </div>
          ))}
          {isRefining && (
            <div style={{ alignSelf: 'flex-start', background: 'rgba(255,255,255,0.1)', padding: '0.8rem 1rem', borderRadius: 12, fontSize: '0.9rem' }}>
              <span className="typing-dot">.</span><span className="typing-dot">.</span><span className="typing-dot">.</span>
            </div>
          )}
        </div>
        <div style={{ padding: '1rem', borderTop: '1px solid rgba(255,255,255,0.1)' }}>
          <form onSubmit={handleRefine} style={{ display: 'flex', gap: '0.5rem' }}>
            <input 
              type="text" value={refineInput} onChange={e => setRefineInput(e.target.value)}
              placeholder="e.g. Make headers green..." disabled={isRefining}
              style={{ flex: 1, padding: '0.6rem', borderRadius: 6, border: '1px solid rgba(255,255,255,0.2)', background: 'rgba(0,0,0,0.3)', color: 'white' }}
            />
            <button type="submit" disabled={isRefining || !refineInput.trim()} style={{ padding: '0.6rem 1rem', background: 'var(--accent-color)', color: 'white', borderRadius: 6, border: 'none', cursor: 'pointer' }}>
              Send
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
