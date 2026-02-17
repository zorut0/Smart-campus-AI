import { useEffect, useState } from 'react'
import { AlertTriangle, AlertCircle, Info, XCircle, CheckCircle } from 'lucide-react'

/**
 * SafetyAlert Component
 * Displays real-time safety alerts with color-coded risk levels
 */
function SafetyAlert({ alert, onDismiss }) {
  const getRiskColor = (level) => {
    switch(level?.toLowerCase()) {
      case 'critical':
        return 'bg-red-900 border-red-700 text-red-100'
      case 'high':
        return 'bg-orange-900 border-orange-700 text-orange-100'
      case 'medium':
        return 'bg-yellow-900 border-yellow-700 text-yellow-100'
      case 'low':
        return 'bg-blue-900 border-blue-700 text-blue-100'
      default:
        return 'bg-gray-800 border-gray-600 text-gray-100'
    }
  }

  const getRiskIcon = (level) => {
    switch(level?.toLowerCase()) {
      case 'critical':
      case 'high':
        return <AlertTriangle className="w-5 h-5" />
      case 'medium':
        return <AlertCircle className="w-5 h-5" />
      case 'low':
        return <Info className="w-5 h-5" />
      default:
        return <CheckCircle className="w-5 h-5" />
    }
  }

  return (
    <div className={`p-4 rounded-lg border-2 ${getRiskColor(alert.risk_level)} mb-3 relative`}>
      <button
        onClick={onDismiss}
        className="absolute top-2 right-2 opacity-70 hover:opacity-100 transition-opacity"
      >
        <XCircle className="w-4 h-4" />
      </button>
      
      <div className="flex items-start gap-3">
        <div className="mt-0.5">
          {getRiskIcon(alert.risk_level)}
        </div>
        
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1">
            <span className="font-bold text-sm">
              {alert.risk_level ? alert.risk_level.toUpperCase(): 'UNKNOWN'} RISK
            </span>
            {alert.risk_score !== undefined && (
              <span className="text-xs opacity-80">
                Score: {alert.risk_score}
              </span>
            )}
          </div>
          
          <p className="text-sm mb-2">{alert.alert_message || alert.message}</p>
          
          {alert.classroom_id && (
            <div className="text-xs opacity-70">
              Location: {alert.classroom_id}
            </div>
          )}
          
          {alert.timestamp && (
            <div className="text-xs opacity-70 mt-1">
              {new Date(alert.timestamp).toLocaleString()}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

/**
 * SafetyAlertPanel Component
 * Panel showing all active safety alerts
 */
function SafetyAlertPanel({ alerts = [], onClearAll }) {
  const [visibleAlerts, setVisibleAlerts] = useState([])

  useEffect(() => {
    setVisibleAlerts(alerts)
  }, [alerts])

  const handleDismiss = (index) => {
    setVisibleAlerts(prev => prev.filter((_, i) => i !== index))
  }

  const activeAnomalies = visibleAlerts.filter(a => a.is_anomaly)
  
  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-100 flex items-center gap-2">
          <AlertTriangle className="w-5 h-5 text-yellow-500" />
          Safety Alerts
          {activeAnomalies.length > 0 && (
            <span className="bg-red-600 text-white text-xs px-2 py-1 rounded-full">
              {activeAnomalies.length}
            </span>
          )}
        </h3>
        
        {visibleAlerts.length > 0 && (
          <button
            onClick={() => {
              setVisibleAlerts([])
              onClearAll && onClearAll()
            }}
            className="text-xs text-gray-400 hover:text-gray-200 transition-colors"
          >
            Clear All
          </button>
        )}
      </div>

      <div className="max-h-96 overflow-y-auto">
        {visibleAlerts.length === 0 ? (
          <div className="text-center py-8 text-gray-400">
            <CheckCircle className="w-12 h-12 mx-auto mb-2 opacity-50" />
            <p className="text-sm">No active alerts</p>
            <p className="text-xs mt-1">All systems normal</p>
          </div>
        ) : (
          visibleAlerts.map((alert, index) => (
            <SafetyAlert
              key={index}
              alert={alert}
              onDismiss={() => handleDismiss(index)}
            />
          ))
        )}
      </div>
    </div>
  )
}

/**
 * RiskBadge Component
 * Display risk level as a badge
 */
function RiskBadge({ level, score }) {
  const getColor = (level) => {
    switch(level?.toLowerCase()) {
      case 'critical':
        return 'bg-red-600 text-white'
      case 'high':
        return 'bg-orange-600 text-white'
      case 'medium':
        return 'bg-yellow-600 text-black'
      case 'low':
        return 'bg-green-600 text-white'
      default:
        return 'bg-gray-600 text-white'
    }
  }

  return (
    <span className={`px-3 py-1 rounded-full text-xs font-bold ${getColor(level)}`}>
      {level ? level.toUpperCase() : 'UNKNOWN'}
      {score !== undefined && ` (${score})`}
    </span>
  )
}

export { SafetyAlert, SafetyAlertPanel, RiskBadge }
export default SafetyAlertPanel
