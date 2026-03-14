from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from datetime import datetime

import serial

from .config import Settings


@dataclass(slots=True)
class AlertMessage:
    type: str
    label: str
    confidence: float
    time: str
    source: str


class LoRaTransport:
    def __init__(self, settings: Settings) -> None:
        self.enabled = settings.enable_lora
        self._serial = None
        if self.enabled:
            try:
                self._serial = serial.Serial(
                    port=settings.serial_port,
                    baudrate=settings.serial_baudrate,
                    timeout=settings.serial_timeout,
                )
            except serial.SerialException as exc:
                logging.warning("LoRa serial transport unavailable: %s", exc)
                self.enabled = False

    def send_detection(self, label: str, confidence: float, source_id: str) -> None:
        if not self.enabled or self._serial is None:
            return

        payload = AlertMessage(
            type="wildlife_alert",
            label=label,
            confidence=round(confidence, 4),
            time=datetime.now().astimezone().isoformat(timespec="seconds"),
            source=source_id,
        )
        message = json.dumps(asdict(payload), separators=(",", ":")) + "\n"
        self._serial.write(message.encode("utf-8"))
        self._serial.flush()

    def close(self) -> None:
        if self._serial is not None and self._serial.is_open:
            self._serial.close()
