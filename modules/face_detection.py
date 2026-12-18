"""Haar cascade face detection + simple IoU-based tracking."""
import cv2
import os


class FaceDetector:
    def __init__(self):
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        if not os.path.isfile(cascade_path):
            raise FileNotFoundError("Haar cascade file missing")
        self.cascade = cv2.CascadeClassifier(cascade_path)

    def detect(self, bgr_frame):
        """Returns list of (x, y, w, h) in the frame."""
        gray = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2GRAY)
        faces = self.cascade.detectMultiScale(
            gray, scaleFactor=1.15, minNeighbors=5, minSize=(30, 30)
        )
        return [tuple(int(v) for v in f) for f in faces] if len(faces) else []


class FaceTracker:
    """Simple IoU-based tracker preserving face IDs across frames."""

    def __init__(self, iou_thresh=0.3, max_missing=5):
        self.iou_thresh = iou_thresh
        self.max_missing = max_missing
        self.tracks = {}  # id -> {'box': ..., 'missing': int}
        self._next_id = 1

    @staticmethod
    def _iou(a, b):
        ax, ay, aw, ah = a
        bx, by, bw, bh = b
        x1 = max(ax, bx); y1 = max(ay, by)
        x2 = min(ax + aw, bx + bw); y2 = min(ay + ah, by + bh)
        if x2 <= x1 or y2 <= y1:
            return 0.0
        inter = (x2 - x1) * (y2 - y1)
        union = aw * ah + bw * bh - inter
        return inter / union if union else 0.0

    def update(self, boxes):
        assigned = {}
        used = set()
        for fid, t in list(self.tracks.items()):
            best_iou, best_idx = 0.0, -1
            for i, b in enumerate(boxes):
                if i in used:
                    continue
                iou = self._iou(t["box"], b)
                if iou > best_iou:
                    best_iou, best_idx = iou, i
            if best_iou >= self.iou_thresh and best_idx >= 0:
                assigned[best_idx] = fid
                self.tracks[fid]["box"] = boxes[best_idx]
                self.tracks[fid]["missing"] = 0
                used.add(best_idx)

        for i, b in enumerate(boxes):
            if i in assigned:
                continue
            fid = self._next_id
            self._next_id += 1
            self.tracks[fid] = {"box": b, "missing": 0}
            assigned[i] = fid

        # age out lost tracks
        for fid in list(self.tracks.keys()):
            if fid not in assigned.values():
                self.tracks[fid]["missing"] += 1
                if self.tracks[fid]["missing"] > self.max_missing:
                    del self.tracks[fid]

        return [(assigned[i], boxes[i]) for i in range(len(boxes))]