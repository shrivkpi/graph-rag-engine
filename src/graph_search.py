from database import driver, DATABASE


def get_prerequisites(course_code):

    with driver.session(database=DATABASE) as session:

        result = session.run(
            """
            MATCH (c:Course {code: $code})
                  -[:PREREQUISITE]->
                  (p:Course)

            RETURN c.code AS course_code,
                   c.name AS course_name,
                   p.code AS prerequisite_code,
                   p.name AS prerequisite_name
            """,
            code=course_code,
        )

        return [record.data() for record in result]


def get_courses_by_topic(topic):

    with driver.session(database=DATABASE) as session:

        result = session.run(
            """
            MATCH (c:Course)-[:COVERS]->(t:Topic)

            WHERE toLower(t.name) CONTAINS toLower($topic)

            RETURN c.code AS code,
                   c.name AS name,
                   c.department AS department,
                   t.name AS topic
            ORDER BY c.code
            """,
            topic=topic,
        )

        return [record.data() for record in result]


if __name__ == "__main__":

    course = input("Enter course code: ")

    results = get_prerequisites(course)

    print("\nPrerequisites:\n")

    for result in results:
        print(
            f"{result['prerequisite_code']} - "
            f"{result['prerequisite_name']}"
        )