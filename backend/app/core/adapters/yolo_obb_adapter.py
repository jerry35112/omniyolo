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

def postprocess_yolov8_obb(results, max_detections=300) -> DetectionResult:
    boxes, scores, class_ids, class_names, obb_params = [], [], [], [], []

    if results and len(results) > 0 and results[0].obb is not None:
        obb = results[0].obb
        boxes_xyxy = obb.xyxyn.cpu().numpy()
        scores_tensor = obb.conf.cpu().numpy()
        classes_tensor = obb.cls.cpu().numpy().astype(int)
        obb_data = obb.xywhr.cpu().numpy()

        max_k = min(len(boxes_xyxy), max_detections)
        for i in range(max_k):
            boxes.append(boxes_xyxy[i].tolist())
            scores.append(round(float(scores_tensor[i]), 3))
            cid = int(classes_tensor[i])
            class_ids.append(cid)
            class_names.append(COCO_CLASSES[cid] if cid < len(COCO_CLASSES) else f"class_{cid}")
            obb_params.append(obb_data[i].tolist() if i < len(obb_data) else [])

    return DetectionResult(boxes=boxes, scores=scores, class_ids=class_ids, class_names=class_names, masks=obb_params)