import React, { useEffect, useState } from 'react'
import { useClassroom } from "../context/ClassroomContext";
import VideoStream from '../components/VideoStream'

function Emotion() {
  const { classroom } = useClassroom();
  const [emotion, setEmotion] = useState(null)
  const [scores, setScores] = useState(null)
  const [totalFaces, setTotalFaces] = useState(0)
  const [status, setStatus] = useState('connecting')

  useEffect(() => {
    let socket
    let reconnectTimer
    let isUnmounted = false

    const connect = () => {
      if (isUnmounted) return
      
      setStatus('connecting')
      
      try {
        socket = new WebSocket(`ws://localhost:8000/ws/emotion/${classroom}`)

        socket.onopen = () => {
          if (!isUnmounted) {
            setStatus('connected')
            console.log('WebSocket connected for emotion detection')
          }
        }

        socket.onmessage = (event) => {
          if (isUnmounted) return
          
          try {
            const data = JSON.parse(event.data)
            const nextEmotion = data.emotion ?? data.label ?? data.current
            const nextScores = data.scores ?? data.distribution ?? data.emotions ?? null
            const emotionCounts = data.emotions && typeof data.emotions === 'object' ? data.emotions : null
            const computedTotal = emotionCounts
              ? Object.values(emotionCounts).reduce((sum, value) => sum + (Number(value) || 0), 0)
              : 0
            const analyzedFrames = Number(data.analyzed_frames ?? data.analyzedFrames ?? 0) || 0
            const facesPerFrame = Number(data.faces_per_frame ?? data.facesPerFrame ?? 0) || 0
            const fallbackPerFrame = analyzedFrames > 0 ? Math.round(computedTotal / analyzedFrames) : 0
            const rawTotal = Number(data.total_faces ?? data.totalFaces ?? 0) || computedTotal
            const nextTotal = facesPerFrame || fallbackPerFrame || rawTotal
            setEmotion(nextEmotion ?? null)
            setScores(nextScores)
            setTotalFaces(nextTotal)
          } catch (err) {
            setEmotion(event.data || null)
          }
        }

        socket.onerror = (error) => {
          if (!isUnmounted) {
            console.error('WebSocket error:', error)
            setStatus('error')
          }
        }

        socket.onclose = () => {
          if (!isUnmounted) {
            console.log('WebSocket closed, reconnecting...')
            setStatus('disconnected')
            reconnectTimer = window.setTimeout(connect, 3000)
          }
        }
      } catch (error) {
        console.error('Failed to create WebSocket:', error)
        if (!isUnmounted) {
          setStatus('error')
          reconnectTimer = window.setTimeout(connect, 5000)
        }
      }
    }

    connect()

    return () => {
      isUnmounted = true
      if (reconnectTimer) {
        window.clearTimeout(reconnectTimer)
      }
      if (socket && socket.readyState <= 1) {
        socket.close()
      }
    }
  }, [classroom])

  const fallbackEmotions = [
    'happy',
    'neutral',
    'sad',
    'angry',
    'surprise',
    'fear',
    'disgust',
  ]

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">Emotion Detection</h1>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Live Emotion Analysis</h2>
          <VideoStream endpoint={`/video/${classroom}`} />
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Emotion Distribution</h2>
          <div className="mb-6">
            <p className="text-gray-600">Dominant Emotion</p>
            <p className="text-3xl font-bold text-blue-600">
              {emotion === null ? '—' : emotion}
            </p>
            <p className="text-gray-500 text-sm mt-2">
              Faces Detected: <span className="font-semibold">{totalFaces}</span>
            </p>
            <p className="text-gray-500 text-sm capitalize">{status}</p>
          </div>
          <div className="space-y-3">
            <h3 className="text-lg font-semibold text-gray-700 mb-2">All Emotions</h3>
            {(scores ? Object.entries(scores) : fallbackEmotions.map((name) => [name, null])).map(
              ([name, value]) => {
                const percentage = value ?? 0
                return (
                  <div key={name} className="space-y-1">
                    <div className="flex justify-between items-center">
                      <span className="capitalize font-medium text-gray-700">{name}</span>
                      <span className="font-semibold text-gray-900">
                        {value === null || value === undefined ? '—' : `${value}%`}
                      </span>
                    </div>
                    {value !== null && value !== undefined && (
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${percentage}%` }}
                        ></div>
                      </div>
                    )}
                  </div>
                )
              },
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Emotion
