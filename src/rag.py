from vector_search import search_courses
from gemini import generate_answer


def build_context(courses):
    context = []

    for course in courses:
        context.append(
            f"""
Course Code: {course['code']}
Course Name: {course['name']}
Department: {course['department']}
Description: {course['description']}
"""
        )

    return "\n".join(context)


def answer_question(question):

    # Retrieve relevant courses
    courses = search_courses(question, k=5)

    # Build context for Gemini
    context = build_context(courses)

    prompt = f"""
You are a university course advisor.

Answer the user's question using ONLY the course information
provided in the context below.

If the context does not contain enough information to answer
the question, say that the available course data is insufficient.

Do not invent course information.

Context:
{context}

User Question:
{question}

Give a concise and useful answer. Mention relevant course
codes and names when appropriate.
"""

    return generate_answer(prompt)


if __name__ == "__main__":

    question = input("Ask a question: ")

    answer = answer_question(question)

    print("\nAnswer:\n")
    print(answer)