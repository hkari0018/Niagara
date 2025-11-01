from typing import Dict, Any

def decode_bacnet_text(frame: str) -> Dict[str, Any]:
    """
    Example frame:
    device=HVAC_01|ts=...|analogInput:1=2450|analogInput:2=5200|analogInput:3=650|binaryInput:4=1|rssi=-65|latency=45.2|fw=v2.1.4|mfg=Siemens
    """
    try:
        parts = frame.split("|")
        data, meta = {}, {}
        device_id = "unknown"
        fault = False

        for p in parts:
            if "=" not in p:
                continue
            k, v = p.split("=", 1)
            if k == "device":
                device_id = v
            elif k.startswith("analogInput:1"):
                data["temp"] = int(v) / 100.0
            elif k.startswith("analogInput:2"):
                data["humidity"] = int(v) / 100.0
            elif k.startswith("analogInput:3"):
                data["co2"] = int(v)
            elif k.startswith("binaryInput:4"):
                data["fan"] = bool(int(v))
            elif k == "rssi":
                meta["rssi"] = int(v)
            elif k == "latency":
                meta["latency_ms"] = float(v)
            elif k == "fw":
                meta["firmware"] = v
            elif k == "mfg":
                meta["manufacturer"] = v

        # basic fault detection
        if any(val is None for val in data.values()):
            fault = True

        return {
            "device_id": device_id,
            "data": data,
            "meta": meta,
            "fault": fault
        }

    except Exception as e:
        return {"error": str(e), "raw": frame}
