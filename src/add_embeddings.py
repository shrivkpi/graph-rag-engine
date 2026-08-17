from database import driver, DATABASE
from embeddings import create_course_text, create_embedding


def get_courses(tx):
    result = tx.run(
        """
        MATCH (c:Course)
        RETURN c.code AS code,
               c.name AS name,
               c.department AS department,
               c.level AS level,
               c.description AS description
        """
    )

    return [record.data() for record in result]


def update_embedding(tx, code, embedding):
    tx.run(
        """
        MATCH (c:Course {code: $code})
        SET c.embedding = $embedding
        """,
        code=code,
        embedding=embedding,
    )


with driver.session(database=DATABASE) as session:

    courses = session.execute_read(get_courses)

    print(f"Found {len(courses)} courses")

    for course in courses:

        text = create_course_text(course)
        embedding = create_embedding(text)

        session.execute_write(
            update_embedding,
            course["code"],
            embedding
        )

        print(f"Embedded {course['code']}")

driver.close()

print("Embeddings added successfully!")