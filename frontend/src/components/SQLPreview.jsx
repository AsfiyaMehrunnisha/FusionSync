export default function SQLPreview({ result }) {
  if (!result) return null;

  return (
    <div className="glass-panel animate-fade-in" style={{ padding: '1.5rem' }}>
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
