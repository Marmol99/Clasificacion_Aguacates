import cv2
import os
import threading
from ultralytics import YOLO

# -------------------------
#  RUTA DEL MODELO
# -------------------------
# Carpeta donde está el archivo que ejecutas
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Ruta dinámica al modelo
BASE_MODEL_PATH = os.path.join(BASE_DIR, "modelos", "aguacatemodel.pt")

print("Cargando modelo YOLOv8...")
model = YOLO(BASE_MODEL_PATH)
print("Modelo cargado con éxito ✔")

# -------------------------
#  CÁMARA
# -------------------------
class CameraStream:
    def __init__(self, cam_index=1):
        self.cam_index = cam_index
        self.cap = None
        self.frame = None
        self.running = False

        # === NUEVO: contadores + memoria de IDs ===
        self.counts = {"sano": 0, "sarna-negra": 0, "antracnosis": 0}
        self.seen_ids = set()

    def start(self):
        if self.running:
            return

        self.cap = cv2.VideoCapture(self.cam_index, cv2.CAP_DSHOW)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        if not self.cap.isOpened():
            raise Exception(f"No se pudo abrir la cámara en el índice {self.cam_index}")

        self.running = True
        threading.Thread(target=self.update, daemon=True).start()

    def update(self):
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                continue

            results = model.track(
                frame,
                imgsz=320,
                conf=0.6,
                iou=0.45,
                persist=True
            )

            # === NUEVO: procesar detecciones ===
            for r in results:
                if r.boxes is not None:
                    for box in r.boxes:
                        cls_id = int(box.cls[0])
                        track_id = int(box.id[0]) if box.id is not None else None

                        class_name = model.names.get(cls_id, "desconocido")

                        if track_id is not None and track_id not in self.seen_ids:
                            self.seen_ids.add(track_id)

                            if class_name == "sano":
                                self.counts["sano"] += 1
                            elif class_name == "sarna-negra":
                                self.counts["sarna-negra"] += 1
                            elif class_name == "antracnosis":
                                self.counts["antracnosis"] += 1

            frame = results[0].plot()
            self.frame = frame

    def stop(self):
        self.running = False
        if self.cap:
            self.cap.release()

