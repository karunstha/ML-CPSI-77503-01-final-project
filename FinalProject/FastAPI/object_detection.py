from typing import List, Union, Dict, Any
from PIL import Image
import numpy as np
from ultralytics import YOLO
import io
import os
from pathlib import Path

try:
    import torch
    _has_torch = True
except Exception:
    _has_torch = False

model = YOLO("my_model.pt", task="detect")

def detect_items(image: Union[str, os.PathLike, Image.Image, bytes, io.BytesIO, "torch.Tensor", np.ndarray]) -> List[Dict[str, Any]]:
    def _pil_to_rgb_arr(img: Image.Image) -> np.ndarray:
        if img.mode != "RGB":
            img = img.convert("RGB")
        return np.asarray(img)

    if isinstance(image, (str, os.PathLike, Path)):
        img = Image.open(str(image))
        img_input = _pil_to_rgb_arr(img)
    elif isinstance(image, Image.Image):
        img_input = _pil_to_rgb_arr(image)
    elif isinstance(image, (bytes, bytearray)):
        img = Image.open(io.BytesIO(image))
        img_input = _pil_to_rgb_arr(img)
    elif isinstance(image, io.BytesIO):
        img = Image.open(image)
        img_input = _pil_to_rgb_arr(img)
    elif _has_torch and isinstance(image, torch.Tensor):
        arr = image.detach().cpu().numpy()
        if arr.ndim == 3 and arr.shape[0] in (1, 3, 4):
            arr = np.transpose(arr, (1, 2, 0))
        if arr.ndim == 2:
            arr = np.stack([arr, arr, arr], axis=-1)
        if arr.ndim == 3:
            if arr.shape[2] == 1:
                arr = np.concatenate([arr, arr, arr], axis=2)
            elif arr.shape[2] == 4:
                arr = arr[:, :, :3]
        img_input = arr
    elif isinstance(image, np.ndarray):
        arr = image
        if arr.ndim == 2:
            arr = np.stack([arr, arr, arr], axis=-1)
        if arr.ndim == 3:
            if arr.shape[2] == 1:
                arr = np.concatenate([arr, arr, arr], axis=2)
            elif arr.shape[2] == 4:
                arr = arr[:, :, :3]
        img_input = arr
    else:
        raise TypeError(
            "image must be a filepath (str or os.PathLike), PIL.Image.Image, bytes, io.BytesIO, "
            + ("torch.Tensor, " if _has_torch else "")
            + "or numpy.ndarray"
        )

    results = model(img_input)
    r = results[0]

    detections: List[Dict[str, Any]] = []
    boxes = getattr(r, "boxes", None)
    names = getattr(model, "names", {})

    if boxes is None:
        return detections

    if hasattr(boxes, "xyxy") and hasattr(boxes, "conf") and hasattr(boxes, "cls"):
        xyxy = boxes.xyxy.cpu().numpy()
        confs = boxes.conf.cpu().numpy()
        clsids = boxes.cls.cpu().numpy().astype(int)
        for box, conf, cid in zip(xyxy, confs, clsids):
            detections.append({
                # "box": [float(box[0]), float(box[1]), float(box[2]), float(box[3])],
                "confidence": float(conf),
                # "class_id": int(cid),
                "class_name": names.get(int(cid), str(int(cid)))
            })
    else:
        data = getattr(boxes, "data", None)
        if data is not None:
            arr = data.cpu().numpy()
            for row in arr:
                if row.shape[0] >= 6:
                    x1, y1, x2, y2, conf, cid = row[:6]
                    cid = int(cid)
                elif row.shape[0] >= 5:
                    x1, y1, x2, y2, conf = row[:5]
                    cid = None
                else:
                    continue
                detections.append({
                    "box": [float(x1), float(y1), float(x2), float(y2)],
                    "confidence": float(conf),
                    "class_id": int(cid) if cid is not None else None,
                    "class_name": names.get(int(cid), str(int(cid))) if cid is not None else None
                })

    return detections

result = detect_items("test2.jpeg")
print(result)