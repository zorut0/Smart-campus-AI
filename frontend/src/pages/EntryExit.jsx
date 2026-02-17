import React, { useEffect, useState } from 'react'
import { useClassroom } from "../context/ClassroomContext";

function EntryExit() {
  const { classroom } = useClassroom();
  const [entries, setEntries] = useState(null)
  const [exits, setExits] = useState(null)
  const [status, setStatus] = useState('loading')

  useEffect(() => {
    let isMounted = true

    const fetchCounts = async () => {
      try {
        const response = await fetch(`http://127.0.0.1:8000/entry-exit/${classroom}`)
        if (!response.ok) {
          throw new Error('Failed to fetch entry/exit counts')
        }
        const data = await response.json()
        const nextEntries =
          data.entries ?? data.total_entries ?? data.entry ?? data.in ?? null
        const nextExits =
          data.exits ?? data.total_exits ?? data.exit ?? data.out ?? null

        if (isMounted) {
          setEntries(nextEntries)
          setExits(nextExits)
          setStatus('ok')
        }
      } catch (err) {
        if (isMounted) {
          setStatus('error')
        }
      }
    }

    fetchCounts()
    const intervalId = setInterval(fetchCounts, 2000)

    return () => {
      isMounted = false
      clearInterval(intervalId)
    }
  }, [classroom])

  return (
    <div className="min-h-[60vh] bg-gray-950 text-gray-100 p-6 rounded-lg">
      <h1 className="text-3xl font-bold mb-6">Entry/Exit Tracking</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-3xl">
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-6 shadow">
          <h2 className="text-lg font-semibold mb-2">Total Entries</h2>
          <p className="text-3xl font-bold text-green-400">
            {entries === null ? '—' : entries}
          </p>
        </div>
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-6 shadow">
          <h2 className="text-lg font-semibold mb-2">Total Exits</h2>
          <p className="text-3xl font-bold text-red-400">
            {exits === null ? '—' : exits}
          </p>
        </div>
      </div>
      {status === 'error' ? (
        <p className="text-red-400 text-sm mt-4">Failed to load entry/exit counts</p>
      ) : null}
    </div>
  )
}

export default EntryExit
