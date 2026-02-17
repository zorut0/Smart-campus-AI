import React, { useEffect, useState } from "react";
import { useClassroom } from "../context/ClassroomContext";

function Dashboard() {
  const API = "http://localhost:8000";

  const { classroom, setClassroom, rooms, roomsLoading } = useClassroom();

  const [peopleCount, setPeopleCount] = useState(null);
  const [crowdStatus, setCrowdStatus] = useState(null);
  const [rlAction, setRlAction] = useState(null);
  const [emotionData, setEmotionData] = useState(null);
  const [dominantEmotion, setDominantEmotion] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;

    async function fetchAll() {
      try {
        setLoading((prev) => prev);
        const [peopleRes, crowdRes, rlRes, emotionRes] = await Promise.all([
          fetch(`${API}/people/${classroom}`),
          fetch(`${API}/crowd/${classroom}`),
          fetch(`${API}/rl/${classroom}`),
          fetch(`${API}/emotion/${classroom}`),
        ]);

        if (
          !peopleRes.ok ||
          !crowdRes.ok ||
          !rlRes.ok ||
          !emotionRes.ok
        ) {
          throw new Error("Failed to fetch dashboard data");
        }

        const [peopleData, crowdData, rlData, emotionJson] =
          await Promise.all([
            peopleRes.json(),
            crowdRes.json(),
            rlRes.json(),
            emotionRes.json(),
          ]);

        if (isMounted) {
          setPeopleCount(
            peopleData.people_count ?? peopleData.count ?? null
          );
          setCrowdStatus(
            crowdData.status ?? crowdData.crowd_status ?? null
          );
          setRlAction(rlData.action ?? rlData.rl_action ?? null);
          setEmotionData(
            emotionJson.scores ?? emotionJson.emotions ?? emotionJson ?? null
          );
          setDominantEmotion(emotionJson.emotion ?? null);
          setError(null);
          setLoading(false);
        }
      } catch (err) {
        if (isMounted) {
          setError(err.message);
          setLoading(false);
        }
      }
    }

    fetchAll();
    const intervalId = setInterval(fetchAll, 1000);

    return () => {
      isMounted = false;
      clearInterval(intervalId);
    };
  }, [classroom]);

  const getDominantEmotion = () => {
    if (dominantEmotion) {
      return dominantEmotion.toUpperCase();
    }
    if (!emotionData || Object.values(emotionData).every(v => v === 0)) {
      return "—";
    }
    return Object.entries(emotionData)
      .reduce((a, b) => (b[1] > a[1] ? b : a))[0]
      ?.toUpperCase() || "—";
  };

  return (
    <div className="pb-8">
      <h1 className="text-4xl font-bold mb-8">
        Smart Campus AI Dashboard
      </h1>

      {/* Classroom selector */}
      <div className="mb-8">
        <label className="block text-sm font-medium text-gray-700 mb-3">
          Select Classroom:
        </label>
        <select
          value={classroom}
          onChange={(e) => setClassroom(e.target.value)}
          className="px-4 py-2 border-2 border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        >
          {roomsLoading && <option>Loading...</option>}
          {!roomsLoading && rooms.length === 0 && (
            <option value={classroom}>Classroom {classroom}</option>
          )}
          {!roomsLoading && rooms.length > 0 && rooms.map((room) => (
            <option key={room.id} value={room.id}>Classroom {room.id}</option>
          ))}
        </select>
      </div>

      {/* Live video stream */}
      <div className="mb-8">
        <h2 className="text-2xl font-bold mb-4">Live Classroom Feed</h2>
        <div 
          className="relative w-full bg-gray-900 rounded-lg overflow-hidden border-4 border-gray-800 shadow-lg"
          style={{maxHeight: "500px"}}
        >
          <img
            key={classroom}
            src={`${API}/video/${classroom}?t=${Date.now()}`}
            alt="Live Stream"
            className="w-full h-auto object-cover"
            style={{maxHeight: "500px"}}
            onError={(e) => {
              e.target.src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 640 480'%3E%3Crect fill='%23333' width='640' height='480'/%3E%3Ctext x='50%25' y='50%25' fill='%23999' text-anchor='middle' dy='.3em' font-size='24' font-family='Arial'%3ELoading stream...%3C/text%3E%3C/svg%3E";
            }}
          />
        </div>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-100 text-red-700 border-l-4 border-red-500 rounded">
          <p className="font-semibold">Error loading data:</p>
          <p>{error}</p>
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {/* People Count Card */}
        <div className="bg-gradient-to-br from-blue-50 to-blue-100 border-2 border-blue-200 p-6 rounded-lg shadow-md hover:shadow-lg transition">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium mb-2">
                People Count
              </p>
              <p className="text-4xl font-bold text-blue-600">
                {loading ? "..." : (peopleCount === null ? "—" : peopleCount)}
              </p>
            </div>
            <div className="text-4xl">👥</div>
          </div>
        </div>

        {/* Crowd Status Card */}
        <div className="bg-gradient-to-br from-purple-50 to-purple-100 border-2 border-purple-200 p-6 rounded-lg shadow-md hover:shadow-lg transition">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium mb-2">
                Crowd Status
              </p>
              <p className="text-2xl font-bold text-purple-600 capitalize">
                {loading ? "..." : (crowdStatus === null ? "—" : crowdStatus)}
              </p>
            </div>
            <div className="text-4xl">📊</div>
          </div>
        </div>

        {/* Emotion Card */}
        <div className="bg-gradient-to-br from-orange-50 to-orange-100 border-2 border-orange-200 p-6 rounded-lg shadow-md hover:shadow-lg transition">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium mb-2">
                Top Emotion
              </p>
              <p className="text-2xl font-bold text-orange-600">
                {loading ? "..." : getDominantEmotion()}
              </p>
            </div>
            <div className="text-4xl">😊</div>
          </div>
        </div>

        {/* RL Action Card */}
        <div className="bg-gradient-to-br from-green-50 to-green-100 border-2 border-green-200 p-6 rounded-lg shadow-md hover:shadow-lg transition">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium mb-2">
                AI Recommendation
              </p>
              <p className="text-lg font-bold text-green-600 line-clamp-2">
                {loading ? "..." : (rlAction === null ? "—" : rlAction.replace(/_/g, " "))}
              </p>
            </div>
            <div className="text-4xl">🤖</div>
          </div>
        </div>
      </div>

      {/* Emotion Distribution */}
      {emotionData && Object.values(emotionData).some(v => v > 0) && (
        <div className="bg-white border-2 border-gray-200 p-8 rounded-lg shadow-md">
          <h2 className="text-2xl font-bold mb-6 text-gray-800">Emotion Distribution</h2>
          <div className="grid grid-cols-4 md:grid-cols-7 gap-3">
            {Object.entries(emotionData).map(([emotion, count]) => {
              const colors = {
                happy: "from-yellow-100 to-yellow-50 text-yellow-600 border-yellow-200",
                neutral: "from-gray-100 to-gray-50 text-gray-600 border-gray-200",
                sad: "from-blue-100 to-blue-50 text-blue-600 border-blue-200",
                angry: "from-red-100 to-red-50 text-red-600 border-red-200",
                surprise: "from-pink-100 to-pink-50 text-pink-600 border-pink-200",
                fear: "from-purple-100 to-purple-50 text-purple-600 border-purple-200",
                disgust: "from-green-100 to-green-50 text-green-600 border-green-200",
              };
              const colorClass = colors[emotion] || "from-gray-100 to-gray-50 text-gray-600 border-gray-200";
              
              return (
                <div 
                  key={emotion} 
                  className={`bg-gradient-to-br ${colorClass} p-4 rounded-lg border-2 hover:shadow-md transition text-center`}
                >
                  <p className="capitalize text-sm font-semibold mb-2">{emotion}</p>
                  <p className="text-3xl font-bold">{count}</p>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
