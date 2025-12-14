# FastAPI YOLO & LLM Integration

## Overview
This project integrates a custom-trained YOLO model with a vision language model (VLM) for detection and analysis tasks.

## Components

### Custom Model
`my_model.pt` is the custom trained model for object detection.

### Testing YOLO Detection
To test the YOLO detection:
```bash
python yolo_detect.py
```
**Note:** You'll need to link up a vLLM instance. This project uses `qwen2.5-vl` for vision language capabilities.

## Setup
pip install -r requirements.txt

## Running the Application

1. **Start the FastAPI backend** (in the FinalProject/FastAPI folder):
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Start the React frontend** (in the FinalProject/videocontext folder):
   ```bash
   npm start
   ```

3. **Connect the frontend to the backend**: Once the React app is running, enter the FastAPI base endpoint (e.g., `http://localhost:8000`) in the textfield.

