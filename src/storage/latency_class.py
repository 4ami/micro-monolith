"""
classify latency function returns the proper class color for latency
achieved by redis/database.
return: green/yellow/red

Green: the response time is excellent class.
Yellow: the response time is good/nature class.
Red: the response time is bad refere to that it tooks long time to
process, and need to investigate the bottleneck.
"""

LATENCY_THRESHOLDS = {
    "redis": {"green": 10, "yellow": 50},
    "database": {"green": 50, "yellow":200}
}

def classify_latency(
    ms:float,
    green:float,
    yellow:float
)->str:
    if ms <= green: return "green"
    elif ms <= yellow: return "yellow"
    return "red"