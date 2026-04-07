import { useState, useEffect } from 'react'
import UploadDocs from './components/UploadDocs'
import Chat from './components/Chat'

function App() {
  const [messages, setMessages] = useState([])
  const [uploadedDocs, setUploadedDocs] = useState([])
  const [isResetting, setIsResetting] = useState(false)

  useEffect(() => {
    fetchHistory()
  }, [])

  const fetchHistory = async () => {
    try {
      const response = await fetch('http://localhost:8000/history')
      if (response.ok) {
        const history = await response.json()
        setMessages(history)
      }
    } catch (error) {
      console.error('Failed to fetch history:', error)
    }
  }

  const handleUploadSuccess = (docNames) => {
    setUploadedDocs(prev => [...prev, ...docNames])
  }

  const handleReset = async () => {
    if (!window.confirm('This will clear all uploaded documents and chat history. Continue?')) return
    setIsResetting(true)
    try {
      const response = await fetch('http://localhost:8000/reset', { method: 'POST' })
      if (response.ok) {
        setMessages([])
        setUploadedDocs([])
      }
    } catch (error) {
      console.error('Reset failed:', error)
    } finally {
      setIsResetting(false)
    }
  }

  return (
    <div style={{
      display: 'flex',
      height: '100vh',
      fontFamily: "'Inter', 'Segoe UI', Arial, sans-serif",
      backgroundColor: '#f0f2f5',
      overflow: 'hidden'
    }}>
      {/* Sidebar */}
      <div style={{
        width: '320px',
        minWidth: '320px',
        backgroundColor: '#1a1a2e',
        display: 'flex',
        flexDirection: 'column',
        boxShadow: '2px 0 12px rgba(0,0,0,0.15)'
      }}>
        {/* Sidebar Header */}
        <div style={{
          padding: '24px 20px 16px',
          borderBottom: '1px solid rgba(255,255,255,0.08)'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
            <span style={{ fontSize: '22px' }}>🛡️</span>
            <h1 style={{ margin: 0, fontSize: '18px', fontWeight: '700', color: '#fff' }}>
              Policy Advisor
            </h1>
          </div>
          <p style={{ margin: 0, fontSize: '12px', color: 'rgba(255,255,255,0.45)' }}>
            AI-powered insurance analysis
          </p>
        </div>

        {/* Upload Section */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '20px' }}>
          <UploadDocs
            onUploadSuccess={handleUploadSuccess}
            uploadedDocs={uploadedDocs}
          />
        </div>

        {/* Reset Button */}
        <div style={{ padding: '16px 20px', borderTop: '1px solid rgba(255,255,255,0.08)' }}>
          <button
            onClick={handleReset}
            disabled={isResetting}
            style={{
              width: '100%',
              padding: '10px',
              backgroundColor: 'transparent',
              color: isResetting ? 'rgba(255,255,255,0.3)' : 'rgba(255,100,100,0.85)',
              border: '1px solid',
              borderColor: isResetting ? 'rgba(255,255,255,0.1)' : 'rgba(255,100,100,0.4)',
              borderRadius: '8px',
              fontSize: '13px',
              fontWeight: '600',
              cursor: isResetting ? 'not-allowed' : 'pointer',
              transition: 'all 0.2s',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '6px'
            }}
            onMouseOver={(e) => {
              if (!isResetting) e.currentTarget.style.backgroundColor = 'rgba(255,100,100,0.12)'
            }}
            onMouseOut={(e) => {
              if (!isResetting) e.currentTarget.style.backgroundColor = 'transparent'
            }}
          >
            {isResetting ? '⏳ Resetting...' : '🗑️ Reset Session'}
          </button>
          <p style={{ margin: '8px 0 0', fontSize: '11px', color: 'rgba(255,255,255,0.25)', textAlign: 'center' }}>
            Clears documents &amp; chat history
          </p>
        </div>
      </div>

      {/* Main Chat Area */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        <Chat
          messages={messages}
          setMessages={setMessages}
          hasDocuments={uploadedDocs.length > 0}
        />
      </div>
    </div>
  )
}

export default App
