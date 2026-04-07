import { useState, useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'

function Chat({ messages, setMessages, hasDocuments }) {
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const sendMessage = async () => {
    if (!input.trim() || loading) return

    const currentInput = input.trim()
    setMessages(prev => [...prev, {
      role: 'user',
      content: currentInput,
      created_at: new Date().toISOString()
    }])
    setInput('')
    setLoading(true)

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: currentInput })
      })

      const data = await response.json()
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: response.ok ? data.reply : `Error: ${data.detail || 'Failed to get response'}`,
        created_at: new Date().toISOString()
      }])
    } catch {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Cannot reach server. Make sure the backend is running.',
        created_at: new Date().toISOString()
      }])
    } finally {
      setLoading(false)
    }
  }

  const formatTime = (ts) =>
    new Date(ts).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      {/* Header */}
      <div style={{
        padding: '18px 28px',
        backgroundColor: '#fff',
        borderBottom: '1px solid #e5e7eb',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
      }}>
        <div>
          <h2 style={{ margin: 0, fontSize: '17px', fontWeight: '700', color: '#111827' }}>
            Insurance Policy Advisor
          </h2>
          <p style={{ margin: '2px 0 0', fontSize: '12px', color: '#9ca3af' }}>
            {hasDocuments
              ? '✓ Documents loaded — ask anything about your policies'
              : 'Upload documents on the left to get started'}
          </p>
        </div>
        <div style={{
          width: '10px', height: '10px', borderRadius: '50%',
          backgroundColor: hasDocuments ? '#4ade80' : '#d1d5db',
          boxShadow: hasDocuments ? '0 0 0 3px rgba(74,222,128,0.2)' : 'none'
        }} />
      </div>

      {/* Messages */}
      <div style={{
        flex: 1,
        overflowY: 'auto',
        padding: '24px 28px',
        backgroundColor: '#f9fafb'
      }}>
        {messages.length === 0 ? (
          <div style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            height: '100%',
            textAlign: 'center',
            color: '#9ca3af'
          }}>
            <div style={{ fontSize: '48px', marginBottom: '16px' }}>🛡️</div>
            <h3 style={{ margin: '0 0 8px', fontSize: '18px', fontWeight: '600', color: '#374151' }}>
              Ready to help
            </h3>
            <p style={{ margin: 0, fontSize: '14px', maxWidth: '360px', lineHeight: '1.6' }}>
              Upload your insurance policy PDFs on the left, then ask me to compare, explain, or recommend.
            </p>
          </div>
        ) : (
          messages.map((msg, i) => (
            <div key={i} style={{
              display: 'flex',
              justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
              marginBottom: '16px',
              gap: '10px',
              alignItems: 'flex-end'
            }}>
              {msg.role === 'assistant' && (
                <div style={{
                  width: '30px', height: '30px', borderRadius: '50%',
                  backgroundColor: '#1a1a2e',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '14px', flexShrink: 0
                }}>🛡️</div>
              )}

              <div style={{ maxWidth: '68%' }}>
                <div style={{
                  padding: '12px 16px',
                  borderRadius: msg.role === 'user' ? '18px 18px 4px 18px' : '18px 18px 18px 4px',
                  backgroundColor: msg.role === 'user' ? '#6366f1' : '#fff',
                  color: msg.role === 'user' ? '#fff' : '#1f2937',
                  boxShadow: '0 1px 4px rgba(0,0,0,0.08)',
                  border: msg.role === 'assistant' ? '1px solid #e5e7eb' : 'none',
                  wordBreak: 'break-word',
                  lineHeight: '1.6',
                  fontSize: '14px'
                }}>
                  {msg.role === 'assistant' ? (
                    <ReactMarkdown
                      components={{
                        p: ({ children }) => <p style={{ margin: '0 0 8px' }}>{children}</p>,
                        h1: ({ children }) => <h1 style={{ fontSize: '17px', fontWeight: '700', margin: '12px 0 6px', color: '#111827' }}>{children}</h1>,
                        h2: ({ children }) => <h2 style={{ fontSize: '15px', fontWeight: '700', margin: '12px 0 6px', color: '#111827' }}>{children}</h2>,
                        h3: ({ children }) => <h3 style={{ fontSize: '14px', fontWeight: '700', margin: '10px 0 4px', color: '#111827' }}>{children}</h3>,
                        strong: ({ children }) => <strong style={{ fontWeight: '700', color: '#111827' }}>{children}</strong>,
                        em: ({ children }) => <em style={{ fontStyle: 'italic' }}>{children}</em>,
                        ul: ({ children }) => <ul style={{ margin: '6px 0', paddingLeft: '20px' }}>{children}</ul>,
                        ol: ({ children }) => <ol style={{ margin: '6px 0', paddingLeft: '20px' }}>{children}</ol>,
                        li: ({ children }) => <li style={{ marginBottom: '4px', lineHeight: '1.5' }}>{children}</li>,
                        code: ({ inline, children }) => inline
                          ? <code style={{ backgroundColor: '#f3f4f6', padding: '1px 5px', borderRadius: '4px', fontSize: '13px', fontFamily: 'monospace' }}>{children}</code>
                          : <pre style={{ backgroundColor: '#f3f4f6', padding: '10px 12px', borderRadius: '6px', overflowX: 'auto', fontSize: '13px', margin: '8px 0' }}><code>{children}</code></pre>,
                        blockquote: ({ children }) => <blockquote style={{ borderLeft: '3px solid #d1d5db', paddingLeft: '12px', margin: '8px 0', color: '#6b7280' }}>{children}</blockquote>,
                        hr: () => <hr style={{ border: 'none', borderTop: '1px solid #e5e7eb', margin: '10px 0' }} />,
                      }}
                    >
                      {msg.content}
                    </ReactMarkdown>
                  ) : (
                    <span style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</span>
                  )}
                </div>
                <div style={{
                  fontSize: '11px',
                  color: '#9ca3af',
                  marginTop: '4px',
                  textAlign: msg.role === 'user' ? 'right' : 'left',
                  paddingLeft: msg.role === 'assistant' ? '4px' : 0,
                  paddingRight: msg.role === 'user' ? '4px' : 0
                }}>
                  {formatTime(msg.created_at)}
                </div>
              </div>

              {msg.role === 'user' && (
                <div style={{
                  width: '30px', height: '30px', borderRadius: '50%',
                  backgroundColor: '#6366f1',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '13px', flexShrink: 0, color: '#fff', fontWeight: '700'
                }}>U</div>
              )}
            </div>
          ))
        )}

        {loading && (
          <div style={{ display: 'flex', alignItems: 'flex-end', gap: '10px', marginBottom: '16px' }}>
            <div style={{
              width: '30px', height: '30px', borderRadius: '50%',
              backgroundColor: '#1a1a2e',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: '14px'
            }}>🛡️</div>
            <div style={{
              padding: '12px 16px',
              borderRadius: '18px 18px 18px 4px',
              backgroundColor: '#fff',
              border: '1px solid #e5e7eb',
              boxShadow: '0 1px 4px rgba(0,0,0,0.08)',
              display: 'flex',
              gap: '4px',
              alignItems: 'center'
            }}>
              {[0, 1, 2].map(i => (
                <div key={i} style={{
                  width: '7px', height: '7px', borderRadius: '50%',
                  backgroundColor: '#9ca3af',
                  animation: `bounce 1.2s ease-in-out ${i * 0.2}s infinite`
                }} />
              ))}
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div style={{
        padding: '16px 28px 20px',
        backgroundColor: '#fff',
        borderTop: '1px solid #e5e7eb'
      }}>
        <div style={{
          display: 'flex',
          gap: '10px',
          alignItems: 'flex-end',
          backgroundColor: '#f3f4f6',
          borderRadius: '12px',
          padding: '8px 8px 8px 16px',
          border: '2px solid transparent',
          transition: 'border-color 0.2s'
        }}
          onFocus={(e) => e.currentTarget.style.borderColor = '#6366f1'}
          onBlur={(e) => e.currentTarget.style.borderColor = 'transparent'}
        >
          <textarea
            value={input}
            onChange={(e) => {
              setInput(e.target.value)
              e.target.style.height = 'auto'
              e.target.style.height = Math.min(e.target.scrollHeight, 120) + 'px'
            }}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault()
                sendMessage()
              }
            }}
            placeholder={hasDocuments ? 'Ask about your policies...' : 'Upload documents first, then ask questions...'}
            disabled={loading}
            rows={1}
            style={{
              flex: 1,
              border: 'none',
              outline: 'none',
              backgroundColor: 'transparent',
              fontSize: '14px',
              color: '#1f2937',
              resize: 'none',
              lineHeight: '1.5',
              padding: '4px 0',
              fontFamily: 'inherit',
              minHeight: '24px',
              maxHeight: '120px',
              overflowY: 'auto'
            }}
          />
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            style={{
              width: '36px', height: '36px',
              borderRadius: '8px',
              backgroundColor: (loading || !input.trim()) ? '#e5e7eb' : '#6366f1',
              color: (loading || !input.trim()) ? '#9ca3af' : '#fff',
              border: 'none',
              cursor: (loading || !input.trim()) ? 'not-allowed' : 'pointer',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: '16px',
              transition: 'all 0.2s',
              flexShrink: 0
            }}
            onMouseOver={(e) => {
              if (!loading && input.trim()) e.currentTarget.style.backgroundColor = '#4f46e5'
            }}
            onMouseOut={(e) => {
              if (!loading && input.trim()) e.currentTarget.style.backgroundColor = '#6366f1'
            }}
          >
            ↑
          </button>
        </div>
        <p style={{ margin: '8px 0 0', fontSize: '11px', color: '#9ca3af', textAlign: 'center' }}>
          Enter to send · Shift+Enter for new line
        </p>
      </div>

      <style>{`
        @keyframes bounce {
          0%, 60%, 100% { transform: translateY(0); }
          30% { transform: translateY(-6px); }
        }
      `}</style>
    </div>
  )
}

export default Chat
