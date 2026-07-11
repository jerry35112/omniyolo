import re

def detect_version(model_path: str) -> str:
    filename = model_path.split("\\")[-1].split("/")[-1]
    match = re.search(r'v(\d+)', filename, re.IGNORECASE)
    if match:
        return f"v{match.group(1)}"
    if "yolov8" in filename.lower():
        return "v8"
    if "yolov11" in filename.lower():
        return "v11"
    if "yolov5" in filename.lower():
        return "v5"
    return "unknown"