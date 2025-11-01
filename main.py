"""
main.py
Orchestrator: runs the multi-protocol simulator, decodes frames, and publishes normalized messages.
"""

from __future__ import annotations
import logging
import signal
import sys
from sensor_simulator import multi_protocol_generator
from protocol_manager import ProtocolManager
from mqtt_publisher import MQTTPublisher, MQTTConfig

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("niagara_poc_multi")

RUNNING = True

def _sigterm(sig, frame):
    global RUNNING
    logger.info("Received signal %s. Stopping...", sig)
    RUNNING = False

def main(broker_host: str = "localhost", broker_port: int = 1883, try_connect: bool = False):
    global RUNNING
    signal.signal(signal.SIGINT, _sigterm)
    signal.signal(signal.SIGTERM, _sigterm)

    mgr = ProtocolManager()
    pub = MQTTPublisher(MQTTConfig(host=broker_host, port=broker_port))

    if try_connect:
        ok = pub.connect(timeout=3)
        if not ok:
            logger.warning("Could not connect to MQTT; running in logging-only mode")

    gen = multi_protocol_generator()
    logger.info("Starting multi-protocol simulation. Press Ctrl+C to stop.")
    try:
        while RUNNING:
            protocol, raw = next(gen)
            logger.info("Received raw frame: protocol=%s raw=%s", protocol, raw)
            normalized = mgr.process(protocol, raw)
            logger.info("Decoded/normalized: %s", normalized)
            pub.publish(normalized)
    except Exception as e:
        logger.exception("Main loop error: %s", e)
    finally:
        pub.disconnect()
        logger.info("Shutdown complete.")

if __name__ == "__main__":
    # Example CLI: python main.py (default no broker connect)
    # To attempt broker connect: set try_connect True below or add CLI arg handling.
    main(broker_host="localhost", broker_port=1883, try_connect=False)
