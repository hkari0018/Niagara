"""
sensor_simulator.py
Enhanced realistic simulation of multi-protocol building sensors:
- Modbus (energy, temperature, humidity)
- BACnet (HVAC, CO₂, fan)
- Zigbee (wireless sensor node)
- Custom IoT JSON (aggregated multi-sensor)
Now includes drift, correlated data, faults, and metadata.
"""

from __future__ import annotations
import random
import struct
import time
import json
from typing import Iterator, Tuple, Dict
from datetime import datetime, timezone


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# --- Simulation State ---
class EnvState:
    """Maintains smooth correlated environmental changes."""
    def __init__(self):
        self.temp = 24.0
        self.humidity = 50.0
        self.co2 = 450
        self.power = 80
        self.occupancy = 0
        self.tick = 0

    def update(self):
        # Occupancy affects CO₂ and fan load
        self.occupancy = random.choice([0, 1]) if random.random() < 0.1 else self.occupancy
        drift = random.uniform(-0.05, 0.05)
        self.temp += drift
        self.temp = max(18, min(30, self.temp + random.gauss(0, 0.1)))
        self.humidity = 40 + (self.temp - 20) * 1.5 + random.gauss(0, 1)
        base_co2 = 420 + (self.occupancy * random.uniform(100, 400))
        self.co2 = base_co2 + random.gauss(0, 10)
        self.power = 50 + (self.temp - 20) * 4 + (self.occupancy * 20) + random.gauss(0, 2)
        self.tick += 1


env = EnvState()


def _maybe_fault(data: Dict[str, float]) -> Dict[str, float]:
    """Randomly introduce faults or missing data."""
    if random.random() < 0.05:  # 5% chance of fault
        fault_type = random.choice(["missing", "out_of_range"])
        key = random.choice(list(data.keys()))
        if fault_type == "missing":
            data[key] = None
        else:
            data[key] *= random.uniform(5, 10)  # spike fault
        data["fault"] = True
    else:
        data["fault"] = False
    return data


def _network_metadata() -> Dict[str, any]:
    return {
        "rssi": random.randint(-85, -45),
        "latency_ms": round(random.uniform(10, 150), 2),
        "manufacturer": random.choice(["Honeywell", "Schneider", "Johnson Controls", "Siemens"]),
        "firmware": f"v{random.randint(1,3)}.{random.randint(0,9)}.{random.randint(0,9)}",
        "battery": round(random.uniform(3.2, 4.2), 2)
    }


# --- Protocol Simulations ---

def generate_modbus_frame(device_id: int = 1) -> str:
    """Modbus RTU frame (hex string) with realistic correlated values."""
    env.update()
    data = _maybe_fault({
        "temp": int(env.temp * 100),
        "humidity": int(env.humidity * 100),
        "power": int(env.power * 10),
    })
    device = device_id & 0xFF
    func = 0x03
    byte_count = 6
    payload = struct.pack(">B B B H H H", device, func, byte_count,
                          data["temp"] or 0, data["humidity"] or 0, data["power"] or 0)
    crc_lo = random.randint(0, 255)
    crc_hi = random.randint(0, 255)
    payload += struct.pack(">B B", crc_lo, crc_hi)
    return payload.hex().upper()


def generate_bacnet_frame(device_name: str = "HVAC_01") -> str:
    env.update()
    data = _maybe_fault({
        "temp": int(env.temp * 100),
        "humidity": int(env.humidity * 100),
        "co2": int(env.co2),
        "fan": 1 if env.occupancy else 0,
    })
    parts = [
        f"analogInput:1={data['temp']}",
        f"analogInput:2={data['humidity']}",
        f"analogInput:3={data['co2']}",
        f"binaryInput:4={data['fan']}",
    ]
    meta = _network_metadata()
    return f"device={device_name}|ts={_now_iso()}|" + "|".join(parts) + "|" + \
           f"rssi={meta['rssi']}|latency={meta['latency_ms']}|fw={meta['firmware']}|mfg={meta['manufacturer']}"


def generate_zigbee_frame(node_id: int = 1) -> str:
    env.update()
    temp_raw = int(env.temp * 100)
    batt = int((_network_metadata()["battery"] - 3.0) * 100)
    rssi = _network_metadata()["rssi"] & 0xFF
    node = node_id & 0xFF
    t_field = struct.pack(">B B H", node, 0x01, temp_raw)
    b_field = struct.pack(">B B B", node, 0x02, batt)
    r_field = struct.pack(">B B B", node, 0x03, rssi)
    frame = t_field + b_field + r_field
    return frame.hex().upper()


def generate_custom_json(device_id: str = "NODE_X") -> str:
    env.update()
    meta = _network_metadata()
    data = _maybe_fault({
        "temp": round(env.temp, 2),
        "humidity": round(env.humidity, 2),
        "co2": round(env.co2, 1),
        "power": round(env.power, 2)
    })
    payload = {
        "id": device_id,
        "metrics": data,
        "meta": meta,
        "ts": _now_iso()
    }
    return json.dumps(payload)


# --- Generator ---

def multi_protocol_generator() -> Iterator[Tuple[str, str]]:
    """Cycle through Modbus, BACnet, Zigbee, and Custom JSON sensors."""
    device_counter = 1
    while True:
        yield ("modbus", generate_modbus_frame(device_counter))
        yield ("bacnet", generate_bacnet_frame(f"HVAC_{device_counter}"))
        yield ("zigbee", generate_zigbee_frame(device_counter))
        yield ("custom", generate_custom_json(f"NODE_{device_counter}"))
        device_counter = (device_counter % 5) + 1
        time.sleep(random.uniform(1, 2))
