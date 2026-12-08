"""Environment-backed application settings."""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY") or os.getenv("GOOGLE_API_KEY", "")
OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL", "nvidia/nemotron-3.5-lightning:free"
)
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
NEO4J_URI = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "")
NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "5"))
