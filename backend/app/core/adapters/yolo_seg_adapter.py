import numpy as np
from app.models.schemas import DetectionResult

COCO_CLASSES = [
    "person","bicycle","car","motorcycle","airplane","bus","train","truck","boat",
    "traffic light","fire hydrant","stop sign","parking meter","bench","bird","cat",
    "dog","horse","sheep","cow","elephant","bear","zebra","giraffe","backpack",
    "umbrella","handbag","tie","suitcase","frisbee","skis","snowboard","sports ball",
    "kite","baseball bat","baseball glove","skateboard","surfboard","tennis racket",
    "bottle","wine glass","cup","fork","knife","spoon","bowl","banana","apple",
    "sandwich","orange","broccoli","carrot","hot dog","pizza","donut","cake","chair",
    "couch","potted plant","bed","dining table","toilet","tv","laptop","mouse",
    "remote","keyboard","cell phone","microwave","oven","toaster","sink","refrigerator",
    "book","clock","vase","scissors","teddy bear","hair drier","toothbrush"
]

def postprocess_yolov8_seg(results, max_detections=300) -> DetectionResult:
    boxes, scores, class_ids, class_names, masks = [], [], [], [], []

    if results and len(results) > 0 and results[0].masks is not None:
        boxes_tensor = results[0].boxes.xyxyn.cpu().numpy()
        scores_tensor = results[0].boxes.conf.cpu().numpy()
        classes_tensor = results[0].boxes.cls.cpu().numpy().astype(int)
        masks_tensor = results[0].masks.xyn  # 归一化多边形点集

        max_k = min(len(boxes_tensor), max_detections)
        for i in range(max_k):
            boxes.append(boxes_tensor[i].tolist())
            scores.append(round(float(scores_tensor[i]), 3))
            cid = int(classes_tensor[i])
            class_ids.append(cid)
            class_names.append(COCO_CLASSES[cid] if cid < len(COCO_CLASSES) else f"class_{cid}")
            masks.append(masks_tensor[i].tolist() if i < len(masks_tensor) else [])

    return DetectionResult(boxes=boxes, scores=scores, class_ids=class_ids, class_names=class_names, masks=masks)