"""
protocol_manager.py
Enhanced version:
Routes raw frames by protocol to the appropriate converter,
and normalizes all outputs (data + metadata + fault status).
"""

from __future__ import annotations
from typing import Any, Dict
from converters.modbus_converter import decode_modbus_hex
from converters.bacnet_converter import decode_bacnet_text
from converters.zigbee_converter import decode_zigbee_hex
from converters.custom_converter import decode_custom_json


class ProtocolManager:
    def __init__(self):
        self._decoders = {
            "modbus": decode_modbus_hex,
            "bacnet": decode_bacnet_text,
            "zigbee": decode_zigbee_hex,
            "custom": decode_custom_json
        }

    def process(self, protocol: str, raw_frame: str) -> Dict[str, Any]:
        """
        Process raw_frame according to protocol.
        Returns a normalized dict with:
        {
          "protocol": "modbus",
          "device_id": "HVAC_01",
          "data": {...},
          "meta": {...},
          "fault": bool
        }
        """
        protocol = protocol.lower()
        decoder = self._decoders.get(protocol)
        if not decoder:
            return {"error": f"Unsupported protocol {protocol}", "raw": raw_frame}

        decoded = decoder(raw_frame)

        # Normalize keys for consistency
        return {
            "protocol": protocol,
            "device_id": decoded.get("device_id", "unknown"),
            "data": decoded.get("data", {}),
            "meta": decoded.get("meta", {}),
            "fault": decoded.get("fault", False)
        }
