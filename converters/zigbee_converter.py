import struct
from typing import Dict, Any

def decode_zigbee_hex(raw_hex: str) -> Dict[str, Any]:
    """
    Zigbee frame: [node][type][len/data...]
    For our simulated format: node/type/value sets
    """
    try:
        raw = bytes.fromhex(raw_hex)
        if len(raw) < 9:
            raise ValueError("Incomplete Zigbee frame")

        # unpack simulated fields
        node, t_type, temp_raw = struct.unpack(">B B H", raw[:4])
        _, b_type, batt = struct.unpack(">B B B", raw[4:7])
        _, r_type, rssi = struct.unpack(">B B B", raw[7:10])

        data = {
            "temp": temp_raw / 100.0,
            "battery": batt,
        }
        meta = {"rssi": -abs(rssi)}

        fault = any(val is None for val in data.values())

        return {
            "device_id": f"Zigbee_{node}",
            "data": data,
            "meta": meta,
            "fault": fault
        }

    except Exception as e:
        return {"error": str(e), "raw": raw_hex}
