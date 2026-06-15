export default function SQLPreview({ result }) {
  if (!result) return null;

  return (
    <div className="glass-panel animate-fade-in" style={{ padding: '1.5rem' }}>
      {/* Module Detection Card */}
      {result.detected_module && (
        <div style={{ 
          background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(168, 85, 247, 0.15))',
          border: '1px solid rgba(168, 85, 247, 0.3)',
          borderRadius: '12px',
          padding: '1.25rem',
          marginBottom: '1.5rem',
          position: 'relative',
          overflow: 'hidden'
        }}>
          <div style={{
            position: 'absolute',
            top: 0,
            left: 0,
            height: '100%',
            width: '4px',
            background: 'linear-gradient(to bottom, #6366f1, #a855f7)'
          }} />
          
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '2rem', alignItems: 'center' }}>
            <div>
              <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', tracking: '0.05em', color: 'rgba(255, 255, 255, 0.5)', marginBottom: '0.25rem', fontWeight: 'bold' }}>
                Detected Module
              </div>
              <div style={{ fontSize: '1.1rem', fontWeight: '700', color: '#f8fafc' }}>
                {result.detected_module}
              </div>
            </div>
            
            <div>
              <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', tracking: '0.05em', color: 'rgba(255, 255, 255, 0.5)', marginBottom: '0.25rem', fontWeight: 'bold' }}>
                Target REST API
              </div>
              <div style={{ fontSize: '1.1rem', fontWeight: '700', color: '#a855f7', fontFamily: 'monospace' }}>
                {result.selected_api}
              </div>
            </div>

            <div style={{ flex: 1, minWidth: '200px' }}>
              <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', tracking: '0.05em', color: 'rgba(255, 255, 255, 0.5)', marginBottom: '0.25rem', fontWeight: 'bold' }}>
                Routing Reason
              </div>
              <div style={{ fontSize: '0.9rem', color: '#cbd5e1', fontStyle: 'italic' }}>
                "{result.api_selection_reason}"
              </div>
            </div>
          </div>
        </div>
      )}

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h3 style={{ margin: 0 }}>Generated SQL</h3>
        <div style={{ 
          background: result.confidence_score > 80 ? 'rgba(16, 185, 129, 0.2)' : 'rgba(239, 68, 68, 0.2)',
          color: result.confidence_score > 80 ? 'var(--success-color)' : 'var(--error-color)',
          padding: '0.25rem 0.75rem',
          borderRadius: '999px',
          fontSize: '0.85rem',
          fontWeight: '600'
        }}>
          Confidence: {result.confidence_score}%
        </div>
      </div>
      
      {!result.validation_passed && result.validation_errors.length > 0 && (
        <div style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid var(--error-color)', padding: '1rem', borderRadius: '8px', marginBottom: '1rem', color: 'var(--error-color)' }}>
          <strong>Blocked:</strong> {result.validation_errors.join(" ")}
        </div>
      )}

      <pre style={{ 
        background: 'rgba(0,0,0,0.3)', 
        padding: '1rem', 
        borderRadius: '8px',
        overflowX: 'auto',
        fontFamily: 'monospace',
        fontSize: '0.9rem',
        color: '#e2e8f0',
        marginBottom: '1rem'
      }}>
        <code>{result.generated_sql}</code>
      </pre>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', fontSize: '0.9rem' }}>
        <div>
          <h4 style={{ color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>Business Understanding</h4>
          <p>{result.business_understanding}</p>
        </div>
        <div>
          <h4 style={{ color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>AI Explanation</h4>
          <p>{result.sql_explanation}</p>
        </div>
      </div>
    </div>
  );
}
