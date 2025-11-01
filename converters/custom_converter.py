import json
from typing import Dict, Any

def decode_custom_json(payload: str) -> Dict[str, Any]:
    """
    JSON format:
    {
      "id": "NODE_X",
      "metrics": {"temp":..., "humidity":..., "co2":..., "power":...},
      "meta": {"rssi":..., "latency_ms":..., "manufacturer":..., ...},
      "ts": "..."
    }
    """
    try:
        obj = json.loads(payload)
        data = obj.get("metrics", {})
        meta = obj.get("meta", {})
        fault = data.get("fault", False)
        return {
            "device_id": obj.get("id", "unknown"),
            "data": data,
            "meta": meta,
            "fault": fault
        }
    except Exception as e:
        return {"error": str(e), "raw": payload}
