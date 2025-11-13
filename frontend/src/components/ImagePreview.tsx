import React from 'react'

interface ImagePreviewProps {
  src: string
}

const ImagePreview: React.FC<ImagePreviewProps> = ({ src }) => {
  return (
    <div className="image-preview">
      <img src={src} alt="Preview" />
    </div>
  )
}

export default ImagePreview
