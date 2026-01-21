# app/face_engine.py

from insightface.app import FaceAnalysis

face_app = FaceAnalysis(
    name="buffalo_l",
    providers=["CPUExecutionProvider"]
)

face_app.prepare(ctx_id=0, det_size=(640, 640))


def get_embedding(image_np):
    faces = face_app.get(image_np)

    if len(faces) != 1:
        return None

    return faces[0].embedding