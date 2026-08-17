from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def create_course_text(course):
    return f"""
Course Code: {course['code']}
Course Name: {course['name']}
Department: {course['department']}
Level: {course['level']}
Description: {course['description']}
"""


def create_embedding(text):
    return model.encode(text).tolist()