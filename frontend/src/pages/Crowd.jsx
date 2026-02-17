import React, { useEffect, useState } from 'react'
import { useClassroom } from "../context/ClassroomContext";

function Crowd() {
  const { classroom } = useClassroom();
  const [crowdLevel, setCrowdLevel] = useState(null)
  const [status, setStatus] = useState('loading')

  useEffect(() => {
    let isMounted = true

    const fetchCrowd = async () => {
      try {
        const response = await fetch(`http://127.0.0.1:8000/crowd/${classroom}`)
        if (!response.ok) {
          throw new Error('Failed to fetch crowd status')
        }
        const data = await response.json()
        const level = data.level ?? data.status ?? data.crowd_level ?? data
        if (isMounted) {
          setCrowdLevel(level ?? null)
          setStatus('ok')
        }
      } catch (err) {
        if (isMounted) {
          setStatus('error')
        }
      }
    }

    fetchCrowd()
    const intervalId = setInterval(fetchCrowd, 2000)

    return () => {
      isMounted = false
      clearInterval(intervalId)
    }
  }, [classroom])

  return (
    <div className="min-h-[60vh] bg-gray-950 text-gray-100 p-6 rounded-lg">
      <h1 className="text-3xl font-bold mb-6">Crowd Status</h1>
      <div className="max-w-md bg-gray-900 border border-gray-800 rounded-lg p-6 shadow">
        <h2 className="text-lg font-semibold mb-2">Room {classroom}</h2>
        <p className="text-gray-400 text-sm mb-4">Auto-refresh every 2 seconds</p>
        <div className="flex items-center justify-between">
          <span className="text-gray-300">Crowd Level</span>
          <span className="text-2xl font-bold capitalize">
            {crowdLevel === null ? '—' : crowdLevel}
          </span>
        </div>
        {status === 'error' ? (
          <p className="text-red-400 text-sm mt-4">Failed to load crowd status</p>
        ) : null}
      </div>
    </div>
  )
}

export default Crowd
