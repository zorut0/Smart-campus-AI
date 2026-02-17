import { useEffect, useState } from 'react'
import { useClassroom } from '../context/ClassroomContext'
import { SafetyAlertPanel, RiskBadge } from '../components/SafetyAlerts'
import { Activity, AlertTriangle, TrendingUp, Clock, Eye } from 'lucide-react'

function Anomaly() {
  const { classroom } = useClassroom()
  const [anomalyData, setAnomalyData] = useState(null)
  const [allClassroomsData, setAllClassroomsData] = useState(null)
  const [alertHistory, setAlertHistory] = useState([])
  const [systemStatus, setSystemStatus] = useState(null)
  const [loading, setLoading] = useState(true)
  const [autoRefresh, setAutoRefresh] = useState(true)

  useEffect(() => {
    fetchAnomalyData()
    fetchAlertHistory()
    fetchSystemStatus()
    
    if (autoRefresh) {
      const interval = setInterval(() => {
        fetchAnomalyData()
        fetchAlertHistory()
      }, 5000) // Refresh every 5 seconds
      
      return () => clearInterval(interval)
    }
  }, [classroom, autoRefresh])

  const fetchAnomalyData = async () => {
    try {
      const response = await fetch(`http://localhost:8000/anomaly/${classroom}`)
      const data = await response.json()
      setAnomalyData(data)
      setLoading(false)
    } catch (error) {
      console.error('Error fetching anomaly data:', error)
      setLoading(false)
    }
  }

  const fetchAllClassrooms = async () => {
    try {
      const response = await fetch('http://localhost:8000/anomaly/monitor/all')
      const data = await response.json()
      setAllClassroomsData(data)
    } catch (error) {
      console.error('Error fetching all classrooms data:', error)
    }
  }

  const fetchAlertHistory = async () => {
    try {
      const response = await fetch('http://localhost:8000/anomaly/alerts/history?limit=10')
      const data = await response.json()
      setAlertHistory(data.alerts || [])
    } catch (error) {
      console.error('Error fetching alert history:', error)
    }
  }

  const fetchSystemStatus = async () => {
    try {
      const response = await fetch('http://localhost:8000/anomaly/system/status')
      const data = await response.json()
      setSystemStatus(data)
    } catch (error) {
      console.error('Error fetching system status:', error)
    }
  }

  const clearAlertHistory = async () => {
    try {
      await fetch('http://localhost:8000/anomaly/alerts/history', {
        method: 'DELETE'
      })
      setAlertHistory([])
    } catch (error) {
      console.error('Error clearing alert history:', error)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-950 text-gray-100 p-4 flex items-center justify-center">
        <div className="text-center">
          <Activity className="w-12 h-12 animate-spin mx-auto mb-4 text-blue-500" />
          <p>Loading anomaly detection system...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 p-4">
      <div className="container mx-auto max-w-7xl">
        {/* Header */}
        <div className="mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold mb-2 flex items-center gap-3">
                <AlertTriangle className="w-8 h-8 text-yellow-500" />
                Anomaly Detection & Safety Monitoring
              </h1>
              <p className="text-gray-400">
                Real-time campus safety monitoring using AI-powered anomaly detection
              </p>
            </div>
            
            <div className="flex items-center gap-3">
              <button
                onClick={() => setAutoRefresh(!autoRefresh)}
                className={`px-4 py-2 rounded-lg flex items-center gap-2 transition-colors ${
                  autoRefresh 
                    ? 'bg-green-600 hover:bg-green-700' 
                    : 'bg-gray-700 hover:bg-gray-600'
                }`}
              >
                <Activity className={autoRefresh ? 'animate-spin' : ''} size={16} />
                {autoRefresh ? 'Auto-Refresh ON' : 'Auto-Refresh OFF'}
              </button>
              
              <button
                onClick={fetchAllClassrooms}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg flex items-center gap-2 transition-colors"
              >
                <Eye size={16} />
                Monitor All
              </button>
            </div>
          </div>
        </div>

        {/* System Status */}
        {systemStatus && (
          <div className="bg-gray-900 rounded-lg p-4 mb-6 border border-gray-700">
            <h3 className="text-sm font-semibold mb-3 text-gray-300">System Status</h3>
            <div className="grid grid-cols-4 gap-4">
              <div>
                <p className="text-xs text-gray-400">Model Status</p>
                <p className={`font-semibold ${systemStatus.model_loaded ? 'text-green-400' : 'text-yellow-400'}`}>
                  {systemStatus.model_loaded ? '✓ Loaded' : '⚠ Rule-based'}
                </p>
              </div>
              <div>
                <p className="text-xs text-gray-400">Detection Method</p>
                <p className="font-semibold text-gray-200">{systemStatus.detection_method}</p>
              </div>
              <div>
                <p className="text-xs text-gray-400">Alerts in History</p>
                <p className="font-semibold text-gray-200">{systemStatus.alert_history_count}</p>
              </div>
              <div>
                <p className="text-xs text-gray-400">System Status</p>
                <p className="font-semibold text-green-400">{systemStatus.status}</p>
              </div>
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Anomaly Status */}
          <div className="lg:col-span-2">
            <div className="bg-gray-900 rounded-lg p-6 border border-gray-700 mb-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-bold">Current Status: {classroom}</h2>
                {anomalyData && (
                  <RiskBadge 
                    level={anomalyData.risk_level} 
                    score={anomalyData.risk_score}
                  />
                )}
              </div>

              {anomalyData && (
                <>
                  {/* Alert Message */}
                  <div className={`p-4 rounded-lg mb-4 ${
                    anomalyData.is_anomaly 
                      ? 'bg-red-900/30 border border-red-700' 
                      : 'bg-green-900/30 border border-green-700'
                  }`}>
                    <p className="text-sm">{anomalyData.alert_message}</p>
                  </div>

                  {/* Data Snapshot */}
                  {anomalyData.data_snapshot && (
                    <div className="grid grid-cols-2 gap-4">
                      {/* Crowd Data */}
                      <div className="bg-gray-800 rounded-lg p-4">
                        <h4 className="text-sm font-semibold mb-2 text-gray-300">Crowd Data</h4>
                        <div className="space-y-1 text-sm">
                          <div className="flex justify-between">
                            <span className="text-gray-400">Count:</span>
                            <span className="font-semibold">{anomalyData.data_snapshot.crowd?.count || 0}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-400">Density:</span>
                            <span className="font-semibold">{(anomalyData.data_snapshot.crowd?.density || 0).toFixed(3)}</span>
                          </div>
                        </div>
                      </div>

                      {/* Entry/Exit Data */}
                      <div className="bg-gray-800 rounded-lg p-4">
                        <h4 className="text-sm font-semibold mb-2 text-gray-300">Entry/Exit</h4>
                        <div className="space-y-1 text-sm">
                          <div className="flex justify-between">
                            <span className="text-gray-400">Entries:</span>
                            <span className="font-semibold text-green-400">{anomalyData.data_snapshot.entry_exit?.entries || 0}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-400">Exits:</span>
                            <span className="font-semibold text-red-400">{anomalyData.data_snapshot.entry_exit?.exits || 0}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-400">Net Change:</span>
                            <span className="font-semibold">{anomalyData.data_snapshot.entry_exit?.net_change || 0}</span>
                          </div>
                        </div>
                      </div>

                      {/* Emotion Data */}
                      <div className="bg-gray-800 rounded-lg p-4">
                        <h4 className="text-sm font-semibold mb-2 text-gray-300">Emotion Indicators</h4>
                        <div className="space-y-1 text-sm">
                          <div className="flex justify-between">
                            <span className="text-gray-400">Angry:</span>
                            <span className="font-semibold text-red-400">{((anomalyData.data_snapshot.emotions?.angry || 0) * 100).toFixed(1)}%</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-400">Fear:</span>
                            <span className="font-semibold text-orange-400">{((anomalyData.data_snapshot.emotions?.fear || 0) * 100).toFixed(1)}%</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-400">Happy:</span>
                            <span className="font-semibold text-green-400">{((anomalyData.data_snapshot.emotions?.happy || 0) * 100).toFixed(1)}%</span>
                          </div>
                        </div>
                      </div>

                      {/* People Data */}
                      <div className="bg-gray-800 rounded-lg p-4">
                        <h4 className="text-sm font-semibold mb-2 text-gray-300">Movement Analysis</h4>
                        <div className="space-y-1 text-sm">
                          <div className="flex justify-between">
                            <span className="text-gray-400">Total People:</span>
                            <span className="font-semibold">{anomalyData.data_snapshot.people?.total_people || 0}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-400">Movement Speed:</span>
                            <span className="font-semibold">{(anomalyData.data_snapshot.people?.movement_speed || 0).toFixed(2)} m/s</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Technical Details */}
                  {anomalyData.reconstruction_error !== undefined && (
                    <div className="mt-4 pt-4 border-t border-gray-700">
                      <h4 className="text-xs font-semibold mb-2 text-gray-400">Technical Details</h4>
                      <div className="grid grid-cols-3 gap-4 text-xs">
                        <div>
                          <span className="text-gray-500">Error:</span>
                          <span className="ml-2 font-mono">{anomalyData.reconstruction_error.toFixed(6)}</span>
                        </div>
                        <div>
                          <span className="text-gray-500">Threshold:</span>
                          <span className="ml-2 font-mono">{anomalyData.threshold.toFixed(6)}</span>
                        </div>
                        <div>
                          <span className="text-gray-500">Method:</span>
                          <span className="ml-2">{anomalyData.detection_method || 'AI-based'}</span>
                        </div>
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>

            {/* All Classrooms Monitor */}
            {allClassroomsData && (
              <div className="bg-gray-900 rounded-lg p-6 border border-gray-700">
                <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
                  <TrendingUp className="w-5 h-5" />
                  Campus-Wide Overview
                </h2>
                
                <div className="grid grid-cols-4 gap-4 mb-4">
                  <div className="bg-gray-800 rounded-lg p-3">
                    <p className="text-xs text-gray-400">Total Locations</p>
                    <p className="text-2xl font-bold">{allClassroomsData.total_classrooms}</p>
                  </div>
                  <div className="bg-red-900/30 rounded-lg p-3 border border-red-700">
                    <p className="text-xs text-gray-400">Active Anomalies</p>
                    <p className="text-2xl font-bold text-red-400">{allClassroomsData.total_anomalies}</p>
                  </div>
                  <div className="bg-orange-900/30 rounded-lg p-3 border border-orange-700">
                    <p className="text-xs text-gray-400">High Risk</p>
                    <p className="text-2xl font-bold text-orange-400">{allClassroomsData.risk_summary?.High || 0}</p>
                  </div>
                  <div className="bg-yellow-900/30 rounded-lg p-3 border border-yellow-700">
                    <p className="text-xs text-gray-400">Medium Risk</p>
                    <p className="text-2xl font-bold text-yellow-400">{allClassroomsData.risk_summary?.Medium || 0}</p>
                  </div>
                </div>

                <div className="space-y-2">
                  {allClassroomsData.classrooms?.map((room, idx) => (
                    <div key={idx} className="bg-gray-800 rounded p-3 flex items-center justify-between">
                      <div>
                        <p className="font-semibold">{room.classroom_name}</p>
                        <p className="text-xs text-gray-400">
                          {room.anomaly_status?.alert_message?.substring(0, 50)}...
                        </p>
                      </div>
                      <RiskBadge 
                        level={room.anomaly_status?.risk_level}
                        score={room.anomaly_status?.risk_score}
                      />
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Alert Panel */}
          <div className="lg:col-span-1">
            <SafetyAlertPanel
              alerts={[
                ...(anomalyData?.is_anomaly ? [anomalyData] : []),
                ...alertHistory
              ]}
              onClearAll={clearAlertHistory}
            />

            {/* Alert History */}
            <div className="bg-gray-900 rounded-lg p-4 border border-gray-700 mt-6">
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <Clock className="w-5 h-5" />
                Recent History
              </h3>
              <div className="space-y-2 max-h-64 overflow-y-auto">
                {alertHistory.length === 0 ? (
                  <p className="text-sm text-gray-400 text-center py-4">No recent alerts</p>
                ) : (
                  alertHistory.map((alert, idx) => (
                    <div key={idx} className="bg-gray-800 rounded p-2">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-xs font-semibold">{alert.classroom_id}</span>
                        <RiskBadge level={alert.risk_level} score={alert.risk_score} />
                      </div>
                      <p className="text-xs text-gray-300">{alert.alert_message?.substring(0, 60)}...</p>
                      <p className="text-xs text-gray-500 mt-1">
                        {new Date(alert.timestamp).toLocaleTimeString()}
                      </p>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Anomaly
