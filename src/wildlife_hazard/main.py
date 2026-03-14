from __future__ import annotations

import logging
import time
from datetime import datetime

import cv2

from .alerting import AlertGate
from .camera import CameraError, create_frame_source
from .config import load_settings
from .detector import WildlifeDetector
from .lora import LoRaTransport


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


def main() -> None:
    settings = load_settings()
    logging.info("Starting wildlife hazard detection system")
    logging.info("Model path: %s", settings.model_path)

    if not settings.model_path.exists():
        raise FileNotFoundError(f"Model file not found: {settings.model_path}")

    frame_source = create_frame_source(settings)
    detector = WildlifeDetector(settings)
    alert_gate = AlertGate(settings.alert_cooldown_seconds)
    lora = LoRaTransport(settings)

    try:
        while True:
            frame = frame_source.read()
            detections = detector.detect(frame)

            for detection in detections:
                if alert_gate.should_send(detection):
                    logging.warning(
                        "Hazard detected: %s (%.2f)",
                        detection.label,
                        detection.confidence,
                    )
                    lora.send_detection(
                        label=detection.label,
                        confidence=detection.confidence,
                        source_id=settings.source_id,
                    )

            annotated = detector.annotate(frame, detections)

            if settings.save_detections and detections:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                detector.save_frame(annotated, settings.output_dir, f"detection_{timestamp}.jpg")

            if settings.show_preview:
                cv2.imshow("Wildlife Hazard Detection", annotated)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

            time.sleep(settings.inference_interval_ms / 1000.0)
    except KeyboardInterrupt:
        logging.info("Stopping on keyboard interrupt")
    except CameraError as exc:
        logging.error("Camera failure: %s", exc)
        raise
    finally:
        lora.close()
        frame_source.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
