from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

from .config import Settings


@dataclass(slots=True)
class Detection:
    label: str
    confidence: float
    xyxy: tuple[int, int, int, int]


class WildlifeDetector:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.model = YOLO(str(settings.model_path))

    def detect(self, frame: np.ndarray) -> list[Detection]:
        results = self.model.predict(
            source=frame,
            conf=self.settings.confidence_threshold,
            iou=self.settings.iou_threshold,
            verbose=False,
        )

        detections: list[Detection] = []
        names = results[0].names
        boxes = results[0].boxes
        if boxes is None:
            return detections

        for box in boxes:
            class_id = int(box.cls[0].item())
            confidence = float(box.conf[0].item())
            label = str(names[class_id])
            if label not in self.settings.hazard_classes:
                continue

            x1, y1, x2, y2 = [int(value) for value in box.xyxy[0].tolist()]
            detections.append(
                Detection(
                    label=label,
                    confidence=confidence,
                    xyxy=(x1, y1, x2, y2),
                )
            )
        return detections

    @staticmethod
    def annotate(frame: np.ndarray, detections: list[Detection]) -> np.ndarray:
        annotated = frame.copy()
        for detection in detections:
            x1, y1, x2, y2 = detection.xyxy
            cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 0, 255), 2)
            text = f"{detection.label} {detection.confidence:.2f}"
            cv2.putText(
                annotated,
                text,
                (x1, max(20, y1 - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2,
                cv2.LINE_AA,
            )
        return annotated

    @staticmethod
    def save_frame(frame: np.ndarray, output_dir: Path, filename: str) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / filename
        cv2.imwrite(str(output_path), frame)
        return output_path
