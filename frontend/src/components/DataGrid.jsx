import { useState, useEffect, useMemo } from 'react';

const API = 'http://localhost:8000/api';

export default function DataGrid({ generatedSql, relatedTables = [] }) {
  const [activeTable, setActiveTable]       = useState(null); // null = primary (use SQL)
  const [allData, setAllData]               = useState([]);
  const [columns, setColumns]               = useState([]);       // REST field keys
  const [columnLabels, setColumnLabels]     = useState({});       // key → display label
  const [isLoading, setIsLoading]           = useState(false);
  const [error, setError]                   = useState(null);
  const [endpoint, setEndpoint]             = useState('');
  const [rowCount, setRowCount]             = useState(0);
  const [searchTerm, setSearchTerm]         = useState('');

  // When SQL changes: reset to primary table view
  useEffect(() => {
    if (!generatedSql) return;
    setActiveTable(null);
    setSearchTerm('');
    fetchPrimary();
  }, [generatedSql]);

  // When user clicks a related table tab
  useEffect(() => {
    if (activeTable === null) return;
    setSearchTerm('');
    fetchTable(activeTable);
  }, [activeTable]);

  const _applyResult = (result) => {
    setColumns(result.columns || []);
    // column_labels from backend (REST key → friendly label), fallback to key itself
    setColumnLabels(result.column_labels || {});
    setAllData(result.data || []);
    setEndpoint(result.rest_endpoint || '');
    setRowCount(result.total_fetched || 0);
  };

  const fetchPrimary = async () => {
    setIsLoading(true);
    setError(null);
    setAllData([]);
    setColumns([]);
    setColumnLabels({});
    try {
      const res    = await fetch(`${API}/execute`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ sql: generatedSql }),
      });
      const result = await res.json();
      if (result.error) {
        setError(result.error);
      } else {
        _applyResult(result);
      }
    } catch (err) {
      setError('Cannot reach backend: ' + err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const fetchTable = async (tableName) => {
    setIsLoading(true);
    setError(null);
    setAllData([]);
    setColumns([]);
    setColumnLabels({});
    try {
      const res    = await fetch(`${API}/fusion/table/${tableName}?limit=100`);
      const result = await res.json();
      if (result.error) {
        setError(result.error);
      } else {
        _applyResult(result);
      }
    } catch (err) {
      setError('Cannot reach backend: ' + err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleRefresh = () => {
    setSearchTerm('');
    if (activeTable === null) fetchPrimary();
    else fetchTable(activeTable);
  };

  // Client-side search across all columns
  const filteredData = useMemo(() => {
    if (!searchTerm.trim()) return allData;
    const term = searchTerm.toLowerCase();
    return allData.filter(row =>
      columns.some(col => {
        const v = row[col];
        return v !== null && v !== undefined && String(v).toLowerCase().includes(term);
      })
    );
  }, [allData, columns, searchTerm]);

  if (!generatedSql) return null;

  const tablesForTabs = relatedTables.length > 1 ? relatedTables : [];

  return (
    <div className="glass-panel animate-fade-in" style={{ padding: '1.5rem', marginTop: '1.5rem', marginBottom: '2rem' }}>

      {/* ── Header ── */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.5rem' }}>
        <div>
          <h3 style={{ margin: 0 }}>Live Data from Oracle Fusion</h3>
          {endpoint && (
            <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', marginTop: '0.2rem', wordBreak: 'break-all' }}>
              {endpoint}
            </div>
          )}
        </div>
        <button
          onClick={handleRefresh}
          disabled={isLoading}
          style={{
            padding: '0.4rem 1rem', borderRadius: '6px',
            border: '1px solid rgba(255,255,255,0.15)',
            background: 'rgba(255,255,255,0.07)', color: 'white',
            fontWeight: '600', fontSize: '0.85rem',
            cursor: isLoading ? 'not-allowed' : 'pointer', whiteSpace: 'nowrap',
          }}
        >
          {isLoading ? 'Loading…' : '⟳ Refresh'}
        </button>
      </div>

      {/* ── Table tabs ── */}
      {tablesForTabs.length > 0 && (
        <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap', marginBottom: '1rem' }}>
          <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', alignSelf: 'center', marginRight: '0.25rem' }}>
            Related Tables:
          </span>
          {tablesForTabs.map((tbl, i) => {
            const isActive = i === 0 ? activeTable === null : activeTable === tbl;
            return (
              <button
                key={tbl}
                onClick={() => {
                  if (i === 0) setActiveTable(null);
                  else setActiveTable(tbl);
                }}
                style={{
                  padding: '0.3rem 0.85rem', borderRadius: '999px',
                  border: isActive
                    ? '1px solid rgba(99,102,241,0.8)'
                    : '1px solid rgba(255,255,255,0.15)',
                  background: isActive
                    ? 'rgba(99,102,241,0.25)'
                    : 'rgba(255,255,255,0.05)',
                  color: isActive ? '#a5b4fc' : 'var(--text-secondary)',
                  fontSize: '0.8rem',
                  fontWeight: isActive ? '700' : '400',
                  cursor: 'pointer',
                  transition: 'all 0.15s',
                }}
              >
                {tbl}
              </button>
            );
          })}
        </div>
      )}

      {/* ── Row count badge + Search bar ── */}
      {!isLoading && allData.length > 0 && (
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.75rem' }}>
          {/* Column / row summary */}
          <div style={{
            fontSize: '0.75rem', color: 'var(--text-secondary)',
            background: 'rgba(255,255,255,0.05)',
            padding: '0.25rem 0.65rem', borderRadius: '999px',
            border: '1px solid rgba(255,255,255,0.08)', whiteSpace: 'nowrap',
          }}>
            {columns.length} col{columns.length !== 1 ? 's' : ''} · {allData.length} row{allData.length !== 1 ? 's' : ''}
          </div>

          {/* Search */}
          <div style={{
            flex: 1, display: 'flex', alignItems: 'center',
            background: 'rgba(255,255,255,0.06)',
            border: '1px solid rgba(255,255,255,0.12)',
            borderRadius: '8px', padding: '0.45rem 0.75rem',
          }}>
            <span style={{ color: 'var(--text-secondary)', marginRight: '0.5rem', fontSize: '0.9rem' }}>🔍</span>
            <input
              type="text"
              placeholder="Search any column…"
              value={searchTerm}
              onChange={e => setSearchTerm(e.target.value)}
              style={{
                flex: 1, background: 'transparent', border: 'none',
                outline: 'none', color: 'white', fontSize: '0.85rem',
              }}
            />
            {searchTerm && (
              <button
                onClick={() => setSearchTerm('')}
                style={{ background: 'none', border: 'none', color: 'var(--text-secondary)', cursor: 'pointer', fontSize: '1rem', padding: 0, lineHeight: 1 }}
              >
                ✕
              </button>
            )}
          </div>
          <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', whiteSpace: 'nowrap' }}>
            {searchTerm
              ? `${filteredData.length} / ${allData.length} rows`
              : `${allData.length} rows`}
          </div>
        </div>
      )}

      {/* ── Loading ── */}
      {isLoading && (
        <div style={{ color: 'var(--text-secondary)', padding: '2rem 0', textAlign: 'center' }}>
          Fetching live data from Oracle Fusion…
        </div>
      )}

      {/* ── Error ── */}
      {error && (
        <div style={{
          background: 'rgba(239,68,68,0.1)', border: '1px solid var(--error-color)',
          padding: '1rem', borderRadius: '8px', color: 'var(--error-color)', marginBottom: '1rem',
        }}>
          {error}
        </div>
      )}

      {/* ── Table ── */}
      {!isLoading && filteredData.length > 0 && (
        <div style={{ overflowX: 'auto', background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
            <thead>
              <tr style={{ background: 'rgba(255,255,255,0.07)', borderBottom: '2px solid rgba(99,102,241,0.3)' }}>
                {columns.map(col => (
                  <th key={col} style={{
                    padding: '0.75rem 1rem', fontSize: '0.73rem',
                    color: '#a5b4fc', whiteSpace: 'nowrap',
                    fontWeight: '700', textTransform: 'uppercase', letterSpacing: '0.06em',
                  }}>
                    {/* Use the friendly display label from backend; fallback to raw key */}
                    {columnLabels[col] || col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filteredData.map((row, i) => (
                <tr
                  key={i}
                  style={{
                    borderBottom: '1px solid rgba(255,255,255,0.04)',
                    background: i % 2 === 0 ? 'transparent' : 'rgba(255,255,255,0.02)',
                    transition: 'background 0.12s',
                  }}
                  onMouseEnter={e => e.currentTarget.style.background = 'rgba(99,102,241,0.07)'}
                  onMouseLeave={e => e.currentTarget.style.background = i % 2 === 0 ? 'transparent' : 'rgba(255,255,255,0.02)'}
                >
                  {columns.map(col => {
                    // Data is keyed by exact REST field name — always safe
                    const val     = row[col];
                    const display = val !== null && val !== undefined ? String(val) : '—';
                    const isMatch = searchTerm && display.toLowerCase().includes(searchTerm.toLowerCase());
                    return (
                      <td key={col} style={{
                        padding: '0.6rem 1rem', fontSize: '0.85rem', whiteSpace: 'nowrap',
                        color: (val === null || val === undefined) ? 'rgba(255,255,255,0.25)' : 'inherit',
                        background: isMatch ? 'rgba(99,102,241,0.15)' : 'transparent',
                      }}>
                        {isMatch ? <Highlight text={display} term={searchTerm} /> : display}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* ── No results after search ── */}
      {!isLoading && !error && allData.length > 0 && filteredData.length === 0 && (
        <div style={{ color: 'var(--text-secondary)', padding: '1.5rem 0', textAlign: 'center' }}>
          No rows match <strong>"{searchTerm}"</strong>.
        </div>
      )}

      {/* ── Empty from Fusion ── */}
      {!isLoading && !error && allData.length === 0 && (
        <div style={{ color: 'var(--text-secondary)', padding: '1.5rem 0', textAlign: 'center' }}>
          No rows returned from Oracle Fusion.
        </div>
      )}
    </div>
  );
}

function Highlight({ text, term }) {
  const idx = text.toLowerCase().indexOf(term.toLowerCase());
  if (idx === -1) return <>{text}</>;
  return (
    <>
      {text.slice(0, idx)}
      <mark style={{ background: 'rgba(99,102,241,0.55)', color: 'white', borderRadius: '2px', padding: '0 2px' }}>
        {text.slice(idx, idx + term.length)}
      </mark>
      {text.slice(idx + term.length)}
    </>
  );
}
