export default function MetadataVisualizer({ result }) {
  if (!result) return null;

  return (
    <div className="glass-panel animate-fade-in" style={{ padding: '1.5rem', marginTop: '1.5rem' }}>
      <h3 style={{ marginBottom: '1rem' }}>Metadata Intelligence Grounding</h3>
      
      <div style={{ display: 'flex', gap: '2rem' }}>
        <div style={{ flex: 1 }}>
          <h4 style={{ color: 'var(--text-secondary)', marginBottom: '0.75rem', fontSize: '0.9rem' }}>Related Tables</h4>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {result.related_tables.map((table, i) => (
              <span key={i} style={{ 
                background: 'rgba(59, 130, 246, 0.2)', 
                border: '1px solid rgba(59, 130, 246, 0.5)',
                padding: '0.3rem 0.8rem', 
                borderRadius: '6px',
                fontSize: '0.85rem'
              }}>
                {table}
              </span>
            ))}
          </div>
        </div>

        <div style={{ flex: 2 }}>
          <h4 style={{ color: 'var(--text-secondary)', marginBottom: '0.75rem', fontSize: '0.9rem' }}>Table Relationships</h4>
          <div style={{ 
            background: 'rgba(0,0,0,0.2)', 
            padding: '1rem', 
            borderRadius: '8px',
            fontFamily: 'monospace',
            fontSize: '0.85rem'
          }}>
            {result.table_relationships}
          </div>
        </div>
      </div>
      
      <div style={{ marginTop: '1.5rem' }}>
        <h4 style={{ color: 'var(--text-secondary)', marginBottom: '0.75rem', fontSize: '0.9rem' }}>Optimization Notes</h4>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--success-color)" strokeWidth="2">
            <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
          <span style={{ fontSize: '0.9rem' }}>{result.optimization_notes}</span>
        </div>
      </div>
    </div>
  );
}
