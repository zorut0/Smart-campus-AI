import React, { useEffect, useRef, useState } from 'react'

function VideoStream({ endpoint }) {
  const imgRef = useRef(null)
  const [error, setError] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setError(false)
    setLoading(true)
    
    // Force image reload when endpoint changes
    if (imgRef.current) {
      imgRef.current.src = `http://localhost:8000${endpoint}?t=${Date.now()}`
    }
  }, [endpoint])

  const handleLoad = () => {
    setLoading(false)
    setError(false)
  }

  const handleError = () => {
    setLoading(false)
    setError(true)
  }

  return (
    <div className="relative w-full bg-gray-900 rounded-lg overflow-hidden">
      {loading && !error && (
        <div className="absolute inset-0 flex items-center justify-center bg-gray-800">
          <div className="text-gray-400">Loading stream...</div>
        </div>
      )}
      {error ? (
        <div className="w-full h-96 flex items-center justify-center bg-gray-800">
          <div className="text-center text-gray-400">
            <p className="text-lg mb-2">No Stream Available</p>
            <p className="text-sm">Check if the backend is running</p>
          </div>
        </div>
      ) : (
        <img
          ref={imgRef}
          src={`http://localhost:8000${endpoint}`}
          alt="Video Stream"
          className="w-full h-auto"
          onLoad={handleLoad}
          onError={handleError}
          style={{ 
            imageRendering: 'auto',
            objectFit: 'contain'
          }}
        />
      )}
    </div>
  )
}

export default VideoStream
