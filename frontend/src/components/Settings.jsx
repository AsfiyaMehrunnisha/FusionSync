import { useState } from 'react'

export default function Settings({ onClose }) {
  const [url, setUrl] = useState(localStorage.getItem('fusion_url') || '')
  const [username, setUsername] = useState(localStorage.getItem('fusion_username') || '')
  const [password, setPassword] = useState(localStorage.getItem('fusion_password') || '')
  const [verifySsl, setVerifySsl] = useState((localStorage.getItem('fusion_verify_ssl') || 'true') === 'true')
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(false)

  const saveSettings = async () => {
    localStorage.setItem('fusion_url', url)
    localStorage.setItem('fusion_username', username)
    localStorage.setItem('fusion_password', password)
    localStorage.setItem('fusion_verify_ssl', verifySsl ? 'true' : 'false')
    // Persist to backend .env for test endpoint
    try {
      const res = await fetch('http://localhost:8000/api/fusion/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, username, password, verify_ssl: verifySsl })
      })
      const data = await res.json()
      if (data.saved) {
        setStatus({ ok: true, message: 'Settings saved to backend.' })
      } else {
        setStatus({ ok: false, message: data.error || 'Failed to save on server' })
      }
    } catch (err) {
      setStatus({ ok: false, message: String(err) })
    }
  }

  const testConnection = async () => {
    setLoading(true)
    setStatus(null)
    try {
      // Persist first so the backend /api/fusion/test (which reads .env) can use the values
      const saveRes = await fetch('http://localhost:8000/api/fusion/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, username, password, verify_ssl: verifySsl })
      })
      const saveData = await saveRes.json()
      if (!saveData.saved) {
        setStatus({ ok: false, message: saveData.error || 'Failed to save settings to server' })
        setLoading(false)
        return
      }

      // Now call the existing GET test endpoint which reads backend .env
      const res = await fetch('http://localhost:8000/api/fusion/test')
      const data = await res.json()
      if (data.error) {
        setStatus({ ok: false, message: data.error })
      } else if (data.status_code && data.status_code === 200) {
        setStatus({ ok: true, message: 'Connection successful (200).' })
      } else {
        setStatus({ ok: false, message: JSON.stringify(data).slice(0, 800) })
      }
    } catch (err) {
      setStatus({ ok: false, message: String(err) })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ position: 'fixed', right: 20, top: 70, width: 420, background: 'rgba(15,23,42,0.95)', color: 'white', borderRadius: 8, padding: '1rem', boxShadow: '0 8px 32px rgba(0,0,0,0.6)', zIndex: 60 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <h3 style={{ margin: 0 }}>Fusion Settings</h3>
        <button onClick={onClose} style={{ background: 'transparent', border: 'none', color: 'white', cursor: 'pointer' }}>✕</button>
      </div>

      <label style={{ fontSize: 13, color: '#cbd5e1' }}>Fusion URL</label>
      <input value={url} onChange={e => setUrl(e.target.value)} placeholder="https://..." style={{ width: '100%', padding: '8px', marginTop: 6, marginBottom: 10, borderRadius: 6, border: '1px solid rgba(255,255,255,0.06)', background: 'rgba(255,255,255,0.02)', color: 'white' }} />

      <div style={{ display: 'flex', gap: 8 }}>
        <div style={{ flex: 1 }}>
          <label style={{ fontSize: 13, color: '#cbd5e1' }}>Username</label>
          <input value={username} onChange={e => setUsername(e.target.value)} style={{ width: '100%', padding: '8px', marginTop: 6, marginBottom: 10, borderRadius: 6, border: '1px solid rgba(255,255,255,0.06)', background: 'rgba(255,255,255,0.02)', color: 'white' }} />
        </div>
        <div style={{ flex: 1 }}>
          <label style={{ fontSize: 13, color: '#cbd5e1' }}>Password</label>
          <input type="password" value={password} onChange={e => setPassword(e.target.value)} style={{ width: '100%', padding: '8px', marginTop: 6, marginBottom: 10, borderRadius: 6, border: '1px solid rgba(255,255,255,0.06)', background: 'rgba(255,255,255,0.02)', color: 'white' }} />
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <input id="verifySsl" type="checkbox" checked={verifySsl} onChange={e => setVerifySsl(e.target.checked)} />
        <label htmlFor="verifySsl" style={{ fontSize: 13, color: '#cbd5e1' }}>Verify SSL</label>
      </div>

      <div style={{ display: 'flex', gap: 8 }}>
        <button onClick={testConnection} disabled={loading} style={{ flex: 1, padding: '8px 12px', borderRadius: 6, border: 'none', background: 'var(--primary-color)', color: 'white', cursor: 'pointer' }}>{loading ? 'Testing...' : 'Test Connection'}</button>
        <button onClick={saveSettings} style={{ padding: '8px 12px', borderRadius: 6, border: '1px solid rgba(255,255,255,0.06)', background: 'transparent', color: 'white', cursor: 'pointer' }}>Save</button>
      </div>

      {status && (
        <div style={{ marginTop: 12, padding: 10, borderRadius: 6, background: status.ok ? 'rgba(16,185,129,0.06)' : 'rgba(239,68,68,0.06)', color: status.ok ? '#10B981' : '#ef4444' }}>
          <strong>{status.ok ? 'Success' : 'Error'}:</strong> <span style={{ color: 'inherit' }}>{status.message}</span>
        </div>
      )}
    </div>
  )
}
