# Wildlife Hazard Detection System

Edge-AI wildlife hazard detection for Raspberry Pi 5 using a YOLOv8 model, Pi Camera or USB camera, and LoRa-based alert delivery.

## Software Requirement

- Python 3.10 or newer is recommended on the Raspberry Pi

## Features

- Real-time object detection with Ultralytics YOLO
- Raspberry Pi camera support via `picamera2`
- USB/OpenCV camera fallback
- LoRa alert transmission over serial UART
- Alert cooldown to prevent duplicate spam
- Optional saving of detection snapshots

## Project Structure

```text
wild_life/
├── requirements.txt
├── .env.example
└── src/
    └── wildlife_hazard/
        ├── __init__.py
        ├── alerting.py
        ├── camera.py
        ├── config.py
        ├── detector.py
        ├── lora.py
        └── main.py
```

## Hardware

- Raspberry Pi 5
- Raspberry Pi Camera Module or USB camera
- LoRa module connected over UART
- Power supply suitable for always-on deployment

## Installation

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and update values if needed.

## Run

```bash
python run.py
```

## Important Configuration

- `MODEL_PATH` already points to your provided model:
  `C:\Users\bichu\Desktop\file_v2\yolo_export\best.pt`
- `HAZARD_CLASSES` should contain the model class names you want to trigger alerts for
- `SERIAL_PORT` should match the UART port used by your LoRa module on the Pi

## LoRa Message Format

Alerts are sent as a single JSON line:

```json
{"type":"wildlife_alert","label":"elephant","confidence":0.91,"time":"2026-03-14T15:42:00+05:30","source":"raspberry-pi-5"}
```

## Raspberry Pi Notes

- Enable camera support in Raspberry Pi OS
- Enable UART before using serial LoRa modules
- If `picamera2` is unavailable, the app falls back to OpenCV capture

## Next Recommended Steps

- Update class names after confirming your trained model labels
- Connect the LoRa receiver node to a buzzer, siren, relay, or dashboard
- Add GPS coordinates if you want location-aware alerts
