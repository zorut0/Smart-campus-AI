"""
Anomaly Detection API Routes
Real-time campus safety monitoring endpoints
"""
from fastapi import APIRouter, HTTPException
from app.services.anomaly_service import (
    detect_campus_anomaly,
    get_alert_history,
    clear_alert_history,
    get_system_status
)
import asyncio
from concurrent.futures import ThreadPoolExecutor

router = APIRouter()
executor = ThreadPoolExecutor(max_workers=4)


@router.get("/anomaly/{classroom_id}")
async def check_anomaly(classroom_id: str):
    """
    Check for anomalous activity in a specific classroom
    
    Args:
        classroom_id: ID of the classroom to monitor
        
    Returns:
        Anomaly detection results with risk level and safety alerts
    """
    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            detect_campus_anomaly,
            classroom_id,
            None  # frame parameter
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/anomaly/alerts/history")
async def get_alerts(limit: int = 20):
    """
    Get recent anomaly alerts
    
    Args:
        limit: Maximum number of alerts to return (default: 20)
        
    Returns:
        List of recent safety alerts
    """
    try:
        alerts = get_alert_history(limit=limit)
        return {
            'status': 'success',
            'count': len(alerts),
            'alerts': alerts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/anomaly/alerts/history")
async def clear_alerts():
    """
    Clear alert history
    
    Returns:
        Success message
    """
    try:
        result = clear_alert_history()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/anomaly/system/status")
async def system_status():
    """
    Get anomaly detection system status
    
    Returns:
        System status including model info and operational state
    """
    try:
        status = get_system_status()
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/anomaly/monitor/all")
async def monitor_all_classrooms():
    """
    Monitor all classrooms for anomalies
    
    Returns:
        Anomaly status for all classrooms
    """
    try:
        from app.core.classrooms import get_classroom_list
        
        classrooms = get_classroom_list()
        results = []
        
        loop = asyncio.get_event_loop()
        
        # Check each classroom
        for classroom in classrooms:
            result = await loop.run_in_executor(
                executor,
                detect_campus_anomaly,
                classroom['id'],
                None
            )
            
            results.append({
                'classroom_id': classroom['id'],
                'classroom_name': classroom.get('name', classroom['id']),
                'anomaly_status': result
            })
        
        # Count anomalies by risk level
        risk_summary = {
            'Low': 0,
            'Medium': 0,
            'High': 0,
            'Critical': 0
        }
        
        total_anomalies = 0
        for r in results:
            if r['anomaly_status'].get('is_anomaly', False):
                total_anomalies += 1
                risk_level = r['anomaly_status'].get('risk_level', 'Low')
                if risk_level in risk_summary:
                    risk_summary[risk_level] += 1
        
        return {
            'status': 'success',
            'total_classrooms': len(results),
            'total_anomalies': total_anomalies,
            'risk_summary': risk_summary,
            'classrooms': results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
