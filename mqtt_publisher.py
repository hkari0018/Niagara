"""
mqtt_publisher.py
Publish normalized messages to MQTT topics or log them.
"""

from __future__ import annotations
import json
import logging
from dataclasses import dataclass
from typing import Optional

try:
    import paho.mqtt.client as mqtt
    PAHO = True
except Exception:
    mqtt = None  # type: ignore
    PAHO = False

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

@dataclass
class MQTTConfig:
    host: str = "localhost"
    port: int = 1883
    client_id: Optional[str] = None
    keepalive: int = 60

class MQTTPublisher:
    def __init__(self, cfg: MQTTConfig):
        self.cfg = cfg
        self.client = None
        self.connected = False
        if PAHO:
            client_id = cfg.client_id or f"poc-{int(time.time())}"
            self.client = mqtt.Client(client_id=client_id)
            self.client.on_connect = self._on_connect
            self.client.on_disconnect = self._on_disconnect

    def _on_connect(self, client, userdata, flags, rc):
        self.connected = (rc == 0)
        logger.info("MQTT connected: rc=%s", rc)

    def _on_disconnect(self, client, userdata, rc):
        self.connected = False
        logger.info("MQTT disconnected: rc=%s", rc)

    def connect(self, timeout: int = 5) -> bool:
        if not PAHO:
            logger.info("paho-mqtt not installed; using logging-only publisher")
            return False
        try:
            self.client.connect(self.cfg.host, self.cfg.port, keepalive=self.cfg.keepalive)
            self.client.loop_start()
            # simple wait for connect
            import time
            waited = 0.0
            while waited < timeout:
                if self.connected:
                    return True
                time.sleep(0.1)
                waited += 0.1
            logger.warning("MQTT connect timeout")
            return False
        except Exception as e:
            logger.exception("MQTT connect error: %s", e)
            return False

    def publish(self, normalized: dict) -> bool:
        if not normalized or "device_id" not in normalized:
            logger.warning("Nothing to publish or missing device_id: %s", normalized)
            return False
        topic = f"iot/{normalized.get('protocol', 'unknown')}/{normalized['device_id']}"
        payload = json.dumps({
            "device_id": normalized.get("device_id"),
            "protocol": normalized.get("protocol"),
            "data": normalized.get("data"),
            "timestamp": normalized.get("timestamp")
        }, ensure_ascii=False)
        if PAHO and self.connected:
            try:
                self.client.publish(topic, payload)
                logger.info("Published to %s", topic)
                return True
            except Exception as e:
                logger.exception("Publish failed: %s", e)
                return False
        else:
            # Fallback: structured logging to simulate publish
            logger.info("Simulated publish -> topic: %s payload: %s", topic, payload)
            return False

    def disconnect(self):
        if PAHO and self.client:
            try:
                self.client.loop_stop()
                self.client.disconnect()
            except Exception:
                logger.exception("Error during MQTT disconnect")
