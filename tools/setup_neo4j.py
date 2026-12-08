"""Load the bundled course graph into an empty Neo4j database safely."""
from pathlib import Path
from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD, NEO4J_DATABASE


ROOT = Path(__file__).resolve().parents[1]
GRAPH_FILE = ROOT / "artifacts" / "setup_graph.cypher"
DESTRUCTIVE_STATEMENT = "MATCH (n) DETACH DELETE n"


def load_graph():
    if not NEO4J_PASSWORD:
        raise RuntimeError("Set NEO4J_PASSWORD in .env first.")
    statements = [part.strip() for part in GRAPH_FILE.read_text(encoding="utf-8").split(";") if part.strip()]
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
    try:
        driver.verify_connectivity()
        with driver.session(database=NEO4J_DATABASE) as session:
            tx = session.begin_transaction()
            try:
                existing = tx.run("MATCH (n) RETURN count(n) AS count").single()["count"]
                if existing:
                    raise RuntimeError(
                        f"Refusing to load into a non-empty database ({existing} nodes found). "
                        "Choose an empty database to avoid changing existing data."
                    )
                for statement in statements:
                    # The bundled Cypher starts with a database-wide delete. Skip it;
                    # this loader only populates an empty database and never clears one.
                    if statement.startswith(DESTRUCTIVE_STATEMENT):
                        continue
                    tx.run(statement).consume()
                nodes = tx.run("MATCH (n) RETURN count(n) AS count").single()["count"]
                relationships = tx.run("MATCH ()-[r]->() RETURN count(r) AS count").single()["count"]
                tx.commit()
                return {"nodes": nodes, "relationships": relationships}
            except Exception:
                tx.rollback()
                raise
    finally:
        driver.close()


if __name__ == "__main__":
    print(load_graph())
