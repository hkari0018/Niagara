import struct
from typing import Dict, Any

def decode_modbus_hex(raw_hex: str) -> Dict[str, Any]:
    """
    Decode Modbus-like frame:
    [device_id][func][byte_count][temp][humidity][power][crc_lo][crc_hi]
    """
    try:
        raw = bytes.fromhex(raw_hex)
        if len(raw) < 11:
            raise ValueError("Incomplete Modbus frame")

        device_id, func, byte_count = struct.unpack(">B B B", raw[:3])
        temp_raw, hum_raw, power_raw = struct.unpack(">H H H", raw[3:9])

        data = {
            "temp": temp_raw / 100.0,
            "humidity": hum_raw / 100.0,
            "power": power_raw / 10.0
        }

        fault = any(v is None or v > 5000 for v in [temp_raw, hum_raw])  # simple fault rule

        return {
            "device_id": f"Modbus_{device_id}",
            "data": data,
            "meta": {},
            "fault": fault
        }

    except Exception as e:
        return {"error": str(e), "raw": raw_hex}
