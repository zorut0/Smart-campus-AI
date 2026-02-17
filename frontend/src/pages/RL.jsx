import React, { useEffect, useState } from 'react'
import { useClassroom } from "../context/ClassroomContext";

function RL() {
  const { classroom } = useClassroom();
  const [peopleCount, setPeopleCount] = useState(null)
  const [crowdLevel, setCrowdLevel] = useState(null)
  const [emotionScore, setEmotionScore] = useState(null)
  const [rlAction, setRlAction] = useState(null)
  const [status, setStatus] = useState('loading')

  useEffect(() => {
    let isMounted = true

    const fetchDecision = async () => {
      try {
        const response = await fetch(`http://localhost:8000/rl/${classroom}`)
        if (!response.ok) {
          throw new Error('Failed to fetch RL decision')
        }
        const data = await response.json()

        if (isMounted) {
          const state = data.state ?? {}
          const rawCrowdLevel =
            data.crowd_level ?? state.crowd_level ?? data.crowd ?? data.status ?? null
          const crowdLabelMap = {
            0: 'low',
            1: 'normal',
            2: 'overcrowded',
          }

          setPeopleCount(
            data.people_count ?? state.people ?? data.people ?? data.count ?? null,
          )
          setCrowdLevel(
            Number.isFinite(rawCrowdLevel)
              ? crowdLabelMap[rawCrowdLevel] ?? rawCrowdLevel
              : rawCrowdLevel,
          )
          setEmotionScore(
            data.emotion_score ?? state.emotion_score ?? data.emotion ?? null,
          )
          setRlAction(data.action ?? data.rl_action ?? null)
          setStatus('ok')
        }
      } catch (err) {
        if (isMounted) {
          setStatus('error')
        }
      }
    }

    fetchDecision()
    const intervalId = setInterval(fetchDecision, 2000)

    return () => {
      isMounted = false
      clearInterval(intervalId)
    }
  }, [classroom])

  return (
    <div className="min-h-[60vh] bg-gray-950 text-gray-100 p-6 rounded-lg">
      <h1 className="text-3xl font-bold mb-6">RL Decision Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-6 shadow">
          <p className="text-gray-400 text-sm mb-2">People Count</p>
          <p className="text-3xl font-bold">
            {peopleCount === null ? '—' : peopleCount}
          </p>
        </div>
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-6 shadow">
          <p className="text-gray-400 text-sm mb-2">Crowd Level</p>
          <p className="text-3xl font-bold capitalize">
            {crowdLevel === null ? '—' : crowdLevel}
          </p>
        </div>
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-6 shadow">
          <p className="text-gray-400 text-sm mb-2">Emotion Score</p>
          <p className="text-3xl font-bold">
            {emotionScore === null ? '—' : emotionScore}
          </p>
        </div>
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-6 shadow">
          <p className="text-gray-400 text-sm mb-2">Selected RL Action</p>
          <p className="text-3xl font-bold capitalize">
            {rlAction === null ? '—' : rlAction}
          </p>
        </div>
      </div>
      {status === 'error' ? (
        <p className="text-red-400 text-sm mt-4">Failed to load RL decision data</p>
      ) : null}
    </div>
  )
}

export default RL
