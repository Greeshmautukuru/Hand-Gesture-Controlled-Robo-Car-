# Hand Gesture Controlled Robo Car

A Python-based robotic car project that uses hand gestures for movement control and includes accident/emergency alert functionality. The project uses computer vision for hand-landmark detection, Raspberry Pi GPIO for motor control, an ADXL345 sensor for detecting sudden movement/accident conditions, and email/Telegram notifications with captured images.

## Features
- Hand gesture recognition using MediaPipe Hands and OpenCV.
- Forward, backward, left, right and stop controls.
- Voice feedback using text-to-speech.
- Music playback for configured gesture actions.
- Accident alert using ADXL345 readings.
- Captures a photo when an alert condition is detected.
- Sends alert information and photos through email and Telegram.
- Raspberry Pi GPIO based motor control.

## Technologies / Libraries
- Python
- OpenCV
- MediaPipe
- Raspberry Pi GPIO
- ADXL345
- NumPy
- Pygame
- pyttsx3
- Requests

## Project Structure
```text
Hand-Gesture-Controlled-Robo-Car/
├── main.py
├── requirements.txt
├── README.md

Music files are stored separately on the hardware/memory card and are not included in this repository.

## Important Security Note
The original project document contained email and Telegram credentials. They have been removed from `main.py` before uploading this repository. Replace the placeholder values with your own credentials only in your local copy, and do not commit real passwords, bot tokens, or chat IDs to GitHub.

## How It Works
The camera captures frames and MediaPipe detects hand landmarks. The detected finger-state pattern is mapped to commands such as forward, back, left, right and stop. The corresponding Raspberry Pi GPIO motor function is then called. The ADXL345 sensor is also monitored; when the configured threshold condition is reached, the car is stopped, a photo is captured, and alert notifications are sent.

## Note
This repository is based on the final-year project code provided by the project author. Hardware-specific setup, sensor wiring and local credentials must be configured separately.
## Project Author
