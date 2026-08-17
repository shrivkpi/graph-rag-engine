# IIT Bombay Course Knowledge Graph — Starter Dataset

This is a small, beginner-friendly dataset for the Neo4j + GraphRAG project.

Files:
- courses.csv: course metadata and descriptions
- prerequisites.csv: prerequisite relationships
- course_topics.csv: course-to-topic relationships

Important:
- Course names/codes and some prerequisite relationships are grounded in IIT Bombay public academic sources.
- Relationships marked "Curated project relationship" are intentionally simplified relationships for demonstrating the graph pipeline; they should not be treated as official registration prerequisites.
- The dataset is deliberately small so the project can be completed in 1–2 hours.

Official references used while assembling the starter data:
- IIT Bombay Aerospace Engineering curriculum: https://www.aero.iitb.ac.in/home/curriculum
- IIT Bombay Aerospace Engineering course contents: https://www.aero.iitb.ac.in/home/pdf/curriculum/IITB_AE_PG_CourseContent_20240619.pdf
- IIT Bombay Aerospace Engineering specialization electives: https://www.aero.iitb.ac.in/home/pdf/curriculum/IITB_AE_PG_SpecializationElectives_20221226.pdf
- IIT Bombay Systems and Control M.Tech coursework: https://sc.iitb.ac.in/mtechCourseWork.html
- IIT Bombay CDEEP current course list: https://www.cdeep.iitb.ac.in/vod/vodCloud/current_courselist.php
