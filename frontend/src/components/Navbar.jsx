import { Link, useLocation } from 'react-router-dom'
import { useClassroom } from '../context/ClassroomContext'

function Navbar() {
  const location = useLocation()
  const { classroom, setClassroom, rooms, roomsLoading } = useClassroom()

  const navItems = [
    { path: '/', label: 'Dashboard' },
    { path: '/people', label: 'People' },
    { path: '/emotion', label: 'Emotion' },
    { path: '/entry-exit', label: 'Entry/Exit' },
    { path: '/crowd', label: 'Crowd' },
    { path: '/rl', label: 'RL' },
    { path: '/anomaly', label: 'Safety' },
  ]

  return (
    <nav className="bg-gray-900 text-gray-100 border-b border-gray-800">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-14">
          <div className="flex items-center">
            <h1 className="text-lg font-semibold tracking-wide">Smart Campus AI</h1>
          </div>
          <div className="flex items-center gap-4">
            <select
              value={classroom}
              onChange={(e) => setClassroom(e.target.value)}
              className="bg-gray-800 text-gray-100 px-3 py-2 rounded text-sm font-medium border border-gray-700 focus:outline-none focus:border-gray-500"
            >
              {roomsLoading && <option>Loading...</option>}
              {!roomsLoading && rooms.length === 0 && (
                <option value={classroom}>{classroom}</option>
              )}
              {!roomsLoading && rooms.length > 0 && rooms.map((room) => (
                <option key={room.id} value={room.id}>{room.id}</option>
              ))}
            </select>
            <div className="flex items-center gap-2">
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`px-3 py-1.5 rounded text-sm font-medium transition-colors ${
                  location.pathname === item.path
                    ? 'bg-gray-800 text-white'
                    : 'text-gray-300 hover:bg-gray-800 hover:text-white'
                }`}
              >
                {item.label}
              </Link>
            ))}
            </div>
          </div>
        </div>
      </div>
    </nav>
  )
}

export default Navbar
