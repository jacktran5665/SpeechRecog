# Speech Recognition Overlay(WORK IN PROGRESS)

Real-time speech-to-text overlay that displays transcribed speech in a transparent window on top of other applications.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Ensure `vosk-model-en-us-0.22` folder is in the project directory
   - Download from [Vosk Models](https://alphacephei.com/vosk/models) 

## Usage

```bash
python speech_app.py
```

- Start speaking to see real-time transcription
- Right-click the overlay window to close
- Window stays on top and is transparent

## Requirements

- Python 3.7+
- Working microphone

- See `requirements.txt` for Python packages

