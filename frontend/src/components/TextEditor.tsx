import React from 'react'

interface TextEditorProps {
  text: string
  onChange: (text: string) => void
}

const TextEditor: React.FC<TextEditorProps> = ({ text, onChange }) => {
  return (
    <div className="text-editor">
      <textarea
        value={text}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Extracted text will appear here. Edit as needed..."
        className="editor-textarea"
      />
      <div className="editor-stats">
        <small>{text.length} characters • {text.split(/\s+/).length} words</small>
      </div>
    </div>
  )
}

export default TextEditor
