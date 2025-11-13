import React, { useState } from 'react'

interface ExportOptionsProps {
  onExport: (format: 'excel' | 'word', filename: string) => void
}

const ExportOptions: React.FC<ExportOptionsProps> = ({ onExport }) => {
  const [filename, setFilename] = useState('extracted_data')
  const [exporting, setExporting] = useState(false)

  const handleExport = async (format: 'excel' | 'word') => {
    setExporting(true)
    try {
      await onExport(format, filename)
    } finally {
      setExporting(false)
    }
  }

  return (
    <div className="export-options">
      <input
        type="text"
        value={filename}
        onChange={(e) => setFilename(e.target.value)}
        placeholder="Enter filename"
        className="filename-input"
      />
      
      <div className="export-buttons">
        <button
          className="btn btn-excel"
          onClick={() => handleExport('excel')}
          disabled={exporting}
        >
          {exporting ? '⏳ Exporting...' : '📊 Export as Excel'}
        </button>
        <button
          className="btn btn-word"
          onClick={() => handleExport('word')}
          disabled={exporting}
        >
          {exporting ? '⏳ Exporting...' : '📄 Export as Word'}
        </button>
      </div>
    </div>
  )
}

export default ExportOptions
