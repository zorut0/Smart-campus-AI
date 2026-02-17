import React, { useEffect, useState } from 'react'
import { useClassroom } from "../context/ClassroomContext";
import VideoStream from '../components/VideoStream'

function People() {
  const { classroom } = useClassroom();
  const [peopleCount, setPeopleCount] = useState(null)
  const [status, setStatus] = useState('connecting')

  useEffect(() => {
    let socket
    let reconnectTimer
    let isUnmounted = false

    const connect = () => {
      if (isUnmounted) return
      
      setStatus('connecting')
      
      try {
        socket = new WebSocket(`ws://localhost:8000/ws/people/${classroom}`)

        socket.onopen = () => {
          if (!isUnmounted) {
            setStatus('connected')
            console.log('WebSocket connected for people detection')
          }
        }

        socket.onmessage = (event) => {
          if (isUnmounted) return
          
          try {
            const data = JSON.parse(event.data)
            const nextCount = data.count ?? data.people_count ?? data
            setPeopleCount((prev) => (Number.isFinite(nextCount) ? nextCount : prev))
          } catch (err) {
            const parsed = Number(event.data)
            if (Number.isFinite(parsed)) {
              setPeopleCount(parsed)
            }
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

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">People Detection</h1>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Live Stream</h2>
          <VideoStream endpoint={`/video/${classroom}`} />
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Statistics</h2>
          <div className="space-y-4">
            <div>
              <p className="text-gray-600">Current Count</p>
              <p className="text-3xl font-bold">
                {peopleCount === null ? '—' : peopleCount}
              </p>
            </div>
            <div>
              <p className="text-gray-600">WebSocket Status</p>
              <p className="text-3xl font-bold capitalize">{status}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default People
