from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


def _get_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_list(name: str, default: list[str]) -> list[str]:
    value = os.getenv(name)
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(slots=True)
class Settings:
    model_path: Path
    confidence_threshold: float
    iou_threshold: float
    camera_index: int
    frame_width: int
    frame_height: int
    inference_interval_ms: int
    alert_cooldown_seconds: int
    hazard_classes: list[str]
    enable_lora: bool
    serial_port: str
    serial_baudrate: int
    serial_timeout: float
    source_id: str
    save_detections: bool
    show_preview: bool
    output_dir: Path


def load_settings() -> Settings:
    return Settings(
        model_path=Path(os.getenv("MODEL_PATH", r"C:\Users\bichu\Desktop\file_v2\yolo_export\best.pt")),
        confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", "0.55")),
        iou_threshold=float(os.getenv("IOU_THRESHOLD", "0.45")),
        camera_index=int(os.getenv("CAMERA_INDEX", "0")),
        frame_width=int(os.getenv("FRAME_WIDTH", "1280")),
        frame_height=int(os.getenv("FRAME_HEIGHT", "720")),
        inference_interval_ms=int(os.getenv("INFERENCE_INTERVAL_MS", "200")),
        alert_cooldown_seconds=int(os.getenv("ALERT_COOLDOWN_SECONDS", "15")),
        hazard_classes=_get_list(
            "HAZARD_CLASSES",
            ["elephant", "boar", "deer", "leopard", "bear", "tiger"],
        ),
        enable_lora=_get_bool("ENABLE_LORA", True),
        serial_port=os.getenv("SERIAL_PORT", "/dev/serial0"),
        serial_baudrate=int(os.getenv("SERIAL_BAUDRATE", "9600")),
        serial_timeout=float(os.getenv("SERIAL_TIMEOUT", "2.0")),
        source_id=os.getenv("SOURCE_ID", "raspberry-pi-5"),
        save_detections=_get_bool("SAVE_DETECTIONS", False),
        show_preview=_get_bool("SHOW_PREVIEW", True),
        output_dir=Path(os.getenv("OUTPUT_DIR", "outputs")),
    )
