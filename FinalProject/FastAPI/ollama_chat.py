import requests
import base64
import json
import time
from typing import Tuple


def boot(
    model: str = "qwen2.5vl:latest",
    prompt: str = "hello",
    api_url: str = "http://eac-st-22:11434/api/chat",
    # api_url: str = "http://100.94.123.60:11434/api/chat",
    timeout: int = 30,
) -> float:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }

    start_time = time.time()
    resp = requests.post(api_url, json=payload, timeout=timeout)
    resp.raise_for_status()
    print("Boot response status:", resp.status_code)
    elapsed = time.time() - start_time
    return elapsed


def generate_caption_from_bytes(
    img_bytes: bytes,
    previous_captions: list = [],
    model: str = "qwen2.5vl:latest",
    prompt: str = "Describe key moments in what you see in this image, concise, direct, mention only if you have high confidence. No need to mention 'this image shows' or similar.",
    # prompt: str = "Describe this image, give me, 3 things, action, items detected, intention. 1-2 words for each, except for items",
    # prompt: str = "Develop a story around the image, be direct, just the facts, no need to say 'this image shows' or similar. I'll include the history if there's any. Keep it concise.",
    api_url: str = "http://eac-st-22:11434/api/chat",
    # api_url: str = "http://100.94.123.60:11434/api/chat",
) -> Tuple[str, float]:

    img_b64 = base64.b64encode(img_bytes).decode("utf-8")

    # if(len(previous_captions) > 0):
    #     list_formatted = "\n".join(f"{i+1}. {c}" for i, c in enumerate(previous_captions))
    #     prompt = (
    #         prompt
    #         + "\nPrevious captions:\n"
    #         + list_formatted
    #         + "\nPrevious captions end."
    #     )

    # print("Using prompt with history:\n", prompt)

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt,
                "images": [img_b64],
            }
        ],
        "stream": False,
    }

    start_time = time.time()
    with requests.post(api_url, json=payload, stream=True) as resp:
        resp.raise_for_status()

        caption = ""
        for line in resp.iter_lines():
            if not line:
                continue
            data = json.loads(line.decode("utf-8"))

            if "message" in data and "content" in data["message"]:
                caption += data["message"]["content"]

            if data.get("done"):
                elapsed_time = time.time() - start_time
                return caption, elapsed_time

        elapsed_time = time.time() - start_time
        return caption, elapsed_time


if __name__ == "__main__":
    img_path = "img_cook(small).jpg"
    try:
        import sys

        if len(sys.argv) > 1:
            img_path = sys.argv[1]

        with open(img_path, "rb") as f:
            img_bytes = f.read()

        caption, elapsed = generate_caption_from_bytes(img_bytes)
        print("Final caption:\n", caption)
        print(f"Response time: {elapsed:.2f} seconds")
    except Exception as e:
        print("Error running as script:", e)
