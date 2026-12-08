import json
from config import NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD, NEO4J_DATABASE
from neo4j import GraphDatabase

URI = NEO4J_URI
AUTH = (NEO4J_USERNAME, NEO4J_PASSWORD)

def query_course_graph(search_term: str) -> str:
    """
    Queries Neo4j for a course or topic to find its prerequisites,
    covered topics, and recommended learning resources.
    """
    driver = None
    try:
        if not NEO4J_PASSWORD:
            return json.dumps({"status": "error", "message": "Set NEO4J_PASSWORD in .env."})
        driver = GraphDatabase.driver(URI, auth=AUTH)
        with driver.session(database=NEO4J_DATABASE) as session:
            cypher_query = """
            MATCH (c:Course)
            WHERE toLower(c.name) CONTAINS toLower($term) OR toLower(c.code) CONTAINS toLower($term)
            OPTIONAL MATCH (c)-[:REQUIRES]->(prereq:Course)
            OPTIONAL MATCH (c)-[:COVERS]->(topic:Topic)
            OPTIONAL MATCH (c)-[:RECOMMENDED_RESOURCE]->(c_res:Resource)
            OPTIONAL MATCH (topic)-[:RECOMMENDED_RESOURCE]->(t_res:Resource)
            RETURN c.name AS course_name,
                   c.code AS course_code,
                   collect(DISTINCT prereq.name) AS prerequisites,
                   collect(DISTINCT topic.name) AS topics,
                   collect(DISTINCT {title: c_res.title, type: c_res.type, url: c_res.url}) +
                   collect(DISTINCT {title: t_res.title, type: t_res.type, url: t_res.url}) AS resources
            """
            result = session.run(cypher_query, term=search_term).data()

            if not result:
                return json.dumps({
                    "status": "not_found",
                    "message": f"No course found matching '{search_term}' in the knowledge graph."
                })

            record = result[0]
            clean_resources = [r for r in record["resources"] if r.get("title") is not None]

            output = {
                "status": "success",
                "course": f"{record['course_name']} ({record['course_code']})",
                "prerequisites": record["prerequisites"],
                "topics": record["topics"],
                "recommended_resources": clean_resources
            }
            return json.dumps(output, indent=2)

    except Exception as e:
        return json.dumps({"status": "error", "message": f"Neo4j connection/query error: {str(e)}"})
    finally:
        if driver:
            driver.close()

if __name__ == "__main__":
    print(query_course_graph("Artificial Intelligence"))
