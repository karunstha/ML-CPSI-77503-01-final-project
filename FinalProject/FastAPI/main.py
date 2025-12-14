from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, UploadFile, File, HTTPException
from ollama_chat import boot, generate_caption_from_bytes
import os
import uuid
from object_detection import detect_items

app = FastAPI()

app = FastAPI()

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

boot()

caption_histories = {} 

MAX_HISTORY = 10


def update_caption_history(video_id: str, caption: str):
    if video_id not in caption_histories:
        caption_histories[video_id] = []

    caption_histories[video_id].append(caption)
    if len(caption_histories[video_id]) > MAX_HISTORY:
        caption_histories[video_id].pop(0)


@app.post("/caption")
async def caption_endpoint(
    file: UploadFile = File(...),
    video_id: str = Form(None),
):
    try:
        contents = await file.read()

        history = caption_histories.get(video_id, []) if video_id else []
        debug_dir = "debug_images"
        os.makedirs(debug_dir, exist_ok=True)
        debug_filename = os.path.join(debug_dir, f"debug_image_{uuid.uuid4().hex}.jpg")
        with open(debug_filename, "wb") as img_file:
            img_file.write(contents)

        caption = generate_caption_from_bytes(
            contents,
            previous_captions=history
        )
        print(caption)


        return {
            "caption": caption,
            "video_id": video_id,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
