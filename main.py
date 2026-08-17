import os
import pandas as pd

from dotenv import load_dotenv
from neo4j import GraphDatabase


# Load environment variables
load_dotenv()

URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")
DATABASE = os.getenv("NEO4J_DATABASE")


# Create Neo4j driver
driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)


def clear_database(tx):
    tx.run("MATCH (n) DETACH DELETE n")


def create_course(tx, course):
    tx.run(
        """
        MERGE (c:Course {code: $code})
        SET c.name = $name,
            c.department = $department,
            c.level = $level,
            c.description = $description
        """,
        code=course["course_code"],
        name=course["course_name"],
        department=course["department"],
        level=course["level"],
        description=course["description"],
    )


def create_prerequisite(tx, course_code, prerequisite_code):
    tx.run(
        """
        MATCH (c:Course {code: $course_code})
        MATCH (p:Course {code: $prerequisite_code})
        MERGE (c)-[:PREREQUISITE]->(p)
        """,
        course_code=course_code,
        prerequisite_code=prerequisite_code,
    )


def create_topic_relationship(tx, course_code, topic):
    tx.run(
        """
        MATCH (c:Course {code: $course_code})
        MERGE (t:Topic {name: $topic})
        MERGE (c)-[:COVERS]->(t)
        """,
        course_code=course_code,
        topic=topic,
    )


def load_data():
    courses = pd.read_csv("data/courses.csv")
    prerequisites = pd.read_csv("data/prerequisites.csv")
    topics = pd.read_csv("data/course_topics.csv")

    with driver.session(database=DATABASE) as session:

        print("Clearing existing database...")
        session.execute_write(clear_database)

        print("Loading courses...")
        for _, course in courses.iterrows():
            session.execute_write(create_course, course)

        print("Loading prerequisites...")
        for _, row in prerequisites.iterrows():
            session.execute_write(
                create_prerequisite,
                row["course_code"],
                row["prerequisite_code"],
            )

        print("Loading topics...")
        for _, row in topics.iterrows():
            session.execute_write(
                create_topic_relationship,
                row["course_code"],
                row["topic"],
            )

    print("Data loaded successfully!")


if __name__ == "__main__":

    try:
        driver.verify_connectivity()
        print("Successfully connected to Neo4j!")

        load_data()

    finally:
        driver.close()