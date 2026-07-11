import numpy as np
from app.models.schemas import DetectionResult

SKELETON = [
    (5, 6), (5, 7), (7, 9), (6, 8), (8, 10),
    (11, 12), (5, 11), (6, 12), (11, 13), (13, 15), (12, 14), (14, 16)
]

COCO_CLASSES_POSE = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck",
    "boat", "traffic light", "fire hydrant", "stop sign", "parking meter", "bench",
    "bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra",
    "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
    "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove",
    "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
    "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
    "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch",
    "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse",
    "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
    "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier",
    "toothbrush"
]

def postprocess_yolov8_pose(results, max_detections=300) -> DetectionResult:
    boxes, scores, class_ids, class_names, keypoints_list = [], [], [], [], []

    if results and len(results) > 0 and results[0].keypoints is not None:
        boxes_tensor = results[0].boxes.xyxyn.cpu().numpy()
        scores_tensor = results[0].boxes.conf.cpu().numpy()
        classes_tensor = results[0].boxes.cls.cpu().numpy().astype(int)
        keypoints_tensor = results[0].keypoints.xyn.cpu().numpy()

        max_k = min(len(boxes_tensor), max_detections)
        for i in range(max_k):
            boxes.append(boxes_tensor[i].tolist())
            scores.append(round(float(scores_tensor[i]), 3))
            cid = int(classes_tensor[i])
            class_ids.append(cid)
            class_names.append(COCO_CLASSES_POSE[cid] if cid < len(COCO_CLASSES_POSE) else f"class_{cid}")
            keypoints_list.append(keypoints_tensor[i].tolist() if i < len(keypoints_tensor) else [])

    return DetectionResult(boxes=boxes, scores=scores, class_ids=class_ids, class_names=class_names, masks=keypoints_list)