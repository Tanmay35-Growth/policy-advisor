import { useState, useRef } from 'react'

function UploadDocs({ onUploadSuccess, uploadedDocs }) {
  const [pendingFiles, setPendingFiles] = useState([])
  const [status, setStatus] = useState(null) // { type: 'success'|'error', text: string }
  const [isUploading, setIsUploading] = useState(false)
  const [isDragging, setIsDragging] = useState(false)
  const fileInputRef = useRef(null)

  const addFiles = (newFiles) => {
    const pdfs = Array.from(newFiles).filter(f => f.name.endsWith('.pdf'))
    if (pdfs.length === 0) {
      setStatus({ type: 'error', text: 'Only PDF files are accepted.' })
      return
    }
    setPendingFiles(prev => {
      const existing = new Set(prev.map(f => f.name))
      const unique = pdfs.filter(f => !existing.has(f.name))
      return [...prev, ...unique]
    })
    setStatus(null)
  }

  const removeFile = (name) => {
    setPendingFiles(prev => prev.filter(f => f.name !== name))
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setIsDragging(false)
    addFiles(e.dataTransfer.files)
  }

  const handleUpload = async () => {
    if (pendingFiles.length === 0) {
      setStatus({ type: 'error', text: 'Add at least one PDF file.' })
      return
    }

    setIsUploading(true)
    setStatus(null)

    try {
      const formData = new FormData()
      pendingFiles.forEach(f => formData.append('files', f))

      const response = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData
      })

      if (response.ok) {
        const data = await response.json()
        setStatus({ type: 'success', text: `${data.chunks_stored} chunks indexed` })
        onUploadSuccess(pendingFiles.map(f => f.name))
        setPendingFiles([])
      } else {
        const err = await response.json()
        setStatus({ type: 'error', text: err.detail || 'Upload failed' })
      }
    } catch {
      setStatus({ type: 'error', text: 'Cannot reach server. Is the backend running?' })
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <div>
      <p style={{ margin: '0 0 16px', fontSize: '11px', fontWeight: '600', letterSpacing: '0.08em', color: 'rgba(255,255,255,0.4)', textTransform: 'uppercase' }}>
        Documents
      </p>

      {/* Uploaded docs list */}
      {uploadedDocs.length > 0 && (
        <div style={{ marginBottom: '16px' }}>
          {uploadedDocs.map((name, i) => (
            <div key={i} style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              padding: '8px 10px',
              marginBottom: '6px',
              backgroundColor: 'rgba(255,255,255,0.06)',
              borderRadius: '6px',
              border: '1px solid rgba(255,255,255,0.08)'
            }}>
              <span style={{ fontSize: '14px' }}>📄</span>
              <span style={{
                flex: 1,
                fontSize: '12px',
                color: 'rgba(255,255,255,0.75)',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap'
              }}>{name}</span>
              <span style={{
                fontSize: '10px',
                color: '#4ade80',
                backgroundColor: 'rgba(74,222,128,0.12)',
                padding: '2px 6px',
                borderRadius: '4px',
                fontWeight: '600'
              }}>indexed</span>
            </div>
          ))}
        </div>
      )}

      {/* Drop zone */}
      <div
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        style={{
          border: `2px dashed ${isDragging ? '#6366f1' : 'rgba(255,255,255,0.15)'}`,
          borderRadius: '10px',
          padding: '24px 16px',
          textAlign: 'center',
          cursor: 'pointer',
          backgroundColor: isDragging ? 'rgba(99,102,241,0.1)' : 'rgba(255,255,255,0.03)',
          transition: 'all 0.2s',
          marginBottom: '12px'
        }}
      >
        <div style={{ fontSize: '28px', marginBottom: '8px' }}>📂</div>
        <p style={{ margin: 0, fontSize: '13px', color: 'rgba(255,255,255,0.6)', fontWeight: '500' }}>
          Drop PDFs here
        </p>
        <p style={{ margin: '4px 0 0', fontSize: '11px', color: 'rgba(255,255,255,0.3)' }}>
          or click to browse
        </p>
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf"
          multiple
          style={{ display: 'none' }}
          onChange={(e) => addFiles(e.target.files)}
        />
      </div>

      {/* Pending files */}
      {pendingFiles.length > 0 && (
        <div style={{ marginBottom: '12px' }}>
          {pendingFiles.map((f, i) => (
            <div key={i} style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              padding: '7px 10px',
              marginBottom: '5px',
              backgroundColor: 'rgba(99,102,241,0.12)',
              borderRadius: '6px',
              border: '1px solid rgba(99,102,241,0.25)'
            }}>
              <span style={{ fontSize: '13px' }}>📋</span>
              <span style={{
                flex: 1,
                fontSize: '12px',
                color: 'rgba(255,255,255,0.8)',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap'
              }}>{f.name}</span>
              <button
                onClick={(e) => { e.stopPropagation(); removeFile(f.name) }}
                style={{
                  background: 'none',
                  border: 'none',
                  color: 'rgba(255,255,255,0.4)',
                  cursor: 'pointer',
                  fontSize: '14px',
                  padding: '0',
                  lineHeight: 1
                }}
              >✕</button>
            </div>
          ))}
        </div>
      )}

      {/* Upload button */}
      <button
        onClick={handleUpload}
        disabled={isUploading || pendingFiles.length === 0}
        style={{
          width: '100%',
          padding: '10px',
          backgroundColor: (isUploading || pendingFiles.length === 0) ? 'rgba(99,102,241,0.3)' : '#6366f1',
          color: (isUploading || pendingFiles.length === 0) ? 'rgba(255,255,255,0.4)' : '#fff',
          border: 'none',
          borderRadius: '8px',
          fontSize: '13px',
          fontWeight: '600',
          cursor: (isUploading || pendingFiles.length === 0) ? 'not-allowed' : 'pointer',
          transition: 'all 0.2s'
        }}
        onMouseOver={(e) => {
          if (!isUploading && pendingFiles.length > 0) e.currentTarget.style.backgroundColor = '#4f46e5'
        }}
        onMouseOut={(e) => {
          if (!isUploading && pendingFiles.length > 0) e.currentTarget.style.backgroundColor = '#6366f1'
        }}
      >
        {isUploading ? '⏳ Processing...' : `Upload ${pendingFiles.length > 0 ? `(${pendingFiles.length})` : ''}`}
      </button>

      {/* Status */}
      {status && (
        <div style={{
          marginTop: '10px',
          padding: '8px 12px',
          borderRadius: '6px',
          fontSize: '12px',
          backgroundColor: status.type === 'success' ? 'rgba(74,222,128,0.12)' : 'rgba(248,113,113,0.12)',
          color: status.type === 'success' ? '#4ade80' : '#f87171',
          border: `1px solid ${status.type === 'success' ? 'rgba(74,222,128,0.25)' : 'rgba(248,113,113,0.25)'}`
        }}>
          {status.type === 'success' ? '✓ ' : '✗ '}{status.text}
        </div>
      )}

      {/* Tips */}
      <div style={{
        marginTop: '20px',
        padding: '12px',
        backgroundColor: 'rgba(255,255,255,0.04)',
        borderRadius: '8px',
        border: '1px solid rgba(255,255,255,0.07)'
      }}>
        <p style={{ margin: '0 0 8px', fontSize: '11px', fontWeight: '600', color: 'rgba(255,255,255,0.4)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
          Try asking
        </p>
        {[
          '"40-year-old smoker, 2 dependents — best policy?"',
          '"Compare premiums for non-smokers"',
          '"What does Policy A cover?"'
        ].map((tip, i) => (
          <p key={i} style={{
            margin: '0 0 5px',
            fontSize: '11px',
            color: 'rgba(255,255,255,0.35)',
            lineHeight: '1.4'
          }}>{tip}</p>
        ))}
      </div>
    </div>
  )
}

export default UploadDocs
