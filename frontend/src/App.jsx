import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Dashboard from './pages/Dashboard'
import People from './pages/People'
import Emotion from './pages/Emotion'
import EntryExit from './pages/EntryExit'
import Crowd from './pages/Crowd'
import RL from './pages/RL'
import Anomaly from './pages/Anomaly'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-100">
        <Navbar />
        <main className="container mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/people" element={<People />} />
            <Route path="/emotion" element={<Emotion />} />
            <Route path="/entry-exit" element={<EntryExit />} />
            <Route path="/crowd" element={<Crowd />} />
            <Route path="/rl" element={<RL />} />
            <Route path="/anomaly" element={<Anomaly />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
