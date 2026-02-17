from collections import defaultdict
import math

# Per-classroom state
last_positions = defaultdict(dict)
counts = defaultdict(lambda: {"in": 0, "out": 0})

# Track recent crossings to avoid double counting
recent_crossings = defaultdict(lambda: defaultdict(int))

def side_of_line(point, line_start, line_end):
    """Calculate which side of the line the point is on"""
    return (
        (line_end[0] - line_start[0]) * (point[1] - line_start[1])
        - (line_end[1] - line_start[1]) * (point[0] - line_start[0])
    )

def distance_to_line(point, line_start, line_end):
    """Calculate perpendicular distance from point to line"""
    x0, y0 = point
    x1, y1 = line_start
    x2, y2 = line_end
    
    numerator = abs((y2 - y1) * x0 - (x2 - x1) * y0 + x2 * y1 - y2 * x1)
    denominator = math.sqrt((y2 - y1)**2 + (x2 - x1)**2)
    
    if denominator == 0:
        return float('inf')
    
    return numerator / denominator

def update_entry_exit(classroom_id, centroids, line, in_direction="lr"):
    """Improved entry/exit tracking with debouncing and distance filtering"""
    line_start, line_end = line
    MAX_LINE_DISTANCE = 50  # Maximum distance from line to count crossing
    DEBOUNCE_FRAMES = 10  # Minimum frames between same track_id crossings

    for track_id, (cx, cy) in centroids.items():
        prev = last_positions[classroom_id].get(track_id)
        curr = (cx, cy)

        if prev is not None:
            prev_side = side_of_line(prev, line_start, line_end)
            curr_side = side_of_line(curr, line_start, line_end)

            # Check if actually crossed the line (opposite sides)
            if prev_side * curr_side < 0:
                # Check if close enough to the line
                dist = distance_to_line(curr, line_start, line_end)
                
                if dist < MAX_LINE_DISTANCE:
                    # Check debouncing - avoid counting same person multiple times
                    last_crossing = recent_crossings[classroom_id].get(track_id, -999)
                    current_frame = len(last_positions[classroom_id])  # approximation
                    
                    if current_frame - last_crossing >= DEBOUNCE_FRAMES:
                        if in_direction == "lr":
                            if curr[0] > prev[0]:  # moved left to right
                                counts[classroom_id]["in"] += 1
                                recent_crossings[classroom_id][track_id] = current_frame
                            else:  # moved right to left
                                counts[classroom_id]["out"] += 1
                                recent_crossings[classroom_id][track_id] = current_frame
                        else:
                            if curr[0] < prev[0]:  # moved right to left
                                counts[classroom_id]["in"] += 1
                                recent_crossings[classroom_id][track_id] = current_frame
                            else:  # moved left to right
                                counts[classroom_id]["out"] += 1
                                recent_crossings[classroom_id][track_id] = current_frame

        last_positions[classroom_id][track_id] = curr

def get_counts(classroom_id):
    return counts[classroom_id]
