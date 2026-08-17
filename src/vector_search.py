from database import driver, DATABASE
from embeddings import create_embedding


def search_courses(query, k=5):

    query_embedding = create_embedding(query)

    with driver.session(database=DATABASE) as session:

        result = session.run(
            """
            CALL db.index.vector.queryNodes(
                'course_embeddings',
                $k,
                $embedding
            )
            YIELD node, score

            RETURN node.code AS code,
                   node.name AS name,
                   node.department AS department,
                   node.description AS description,
                   score
            ORDER BY score DESC
            """,
            k=k,
            embedding=query_embedding,
        )

        return [record.data() for record in result]


if __name__ == "__main__":

    query = input("Ask a question: ")

    results = search_courses(query)

    print("\nRelevant courses:\n")

    for course in results:
        print(
            f"{course['code']} - "
            f"{course['name']} "
            f"(score={course['score']:.3f})"
        )