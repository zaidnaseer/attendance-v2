# app/crud.py

import numpy as np
import pickle
from numpy.linalg import norm
from .models import User, Attendance
from .config import MATCH_THRESHOLD


def cosine_similarity(a, b):
    return a @ b / (norm(a) * norm(b))


def find_match(db, embedding):
    users = db.query(User).all()

    for user in users:
        stored_emb = pickle.loads(user.embedding)
        score = cosine_similarity(embedding, stored_emb)

        if score > MATCH_THRESHOLD:
            return user.id

    return None