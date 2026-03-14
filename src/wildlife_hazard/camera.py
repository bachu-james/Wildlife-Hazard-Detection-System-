from __future__ import annotations

import time
from typing import Any

import cv2
import numpy as np

from .config import Settings


class CameraError(RuntimeError):
    """Raised when no supported camera backend can be started."""


class FrameSource:
    def read(self) -> np.ndarray:
        raise NotImplementedError

    def close(self) -> None:
        raise NotImplementedError


class PiCamera2Source(FrameSource):
    def __init__(self, settings: Settings) -> None:
        from picamera2 import Picamera2

        self._camera = Picamera2()
        config = self._camera.create_preview_configuration(
            main={"size": (settings.frame_width, settings.frame_height), "format": "RGB888"}
        )
        self._camera.configure(config)
        self._camera.start()
        time.sleep(1.0)

    def read(self) -> np.ndarray:
        frame = self._camera.capture_array()
        return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

    def close(self) -> None:
        self._camera.stop()


class OpenCVCameraSource(FrameSource):
    def __init__(self, settings: Settings) -> None:
        self._cap = cv2.VideoCapture(settings.camera_index)
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, settings.frame_width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, settings.frame_height)
        if not self._cap.isOpened():
            raise CameraError(f"Unable to open camera index {settings.camera_index}")

    def read(self) -> np.ndarray:
        ok, frame = self._cap.read()
        if not ok or frame is None:
            raise CameraError("Failed to read frame from OpenCV camera")
        return frame

    def close(self) -> None:
        self._cap.release()


def create_frame_source(settings: Settings) -> FrameSource:
    try:
        return PiCamera2Source(settings)
    except Exception:
        pass

    try:
        return OpenCVCameraSource(settings)
    except Exception as exc:
        raise CameraError("Could not initialize PiCamera2 or OpenCV camera source") from exc
