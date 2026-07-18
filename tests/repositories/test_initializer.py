from pathlib import Path

from app.ontology.registry import OntologyRegistry
from scripts.init_neo4j import initialize_graph


class RecordingDriver:
    def __init__(self) -> None:
        self.queries: list[str] = []

    def execute_query(self, query: str, **_params) -> None:
        self.queries.append(query)


def test_all_class_nodes_are_created_before_subclass_edges() -> None:
    driver = RecordingDriver()

    initialize_graph(driver, OntologyRegistry.load(Path("ontology/domain.ttl")))

    class_node_positions = [
        index for index, query in enumerate(driver.queries) if "OWLClass" in query and "MERGE (term" in query
    ]
    subclass_positions = [index for index, query in enumerate(driver.queries) if "RDFS_SUBCLASS_OF" in query]
    assert class_node_positions
    assert subclass_positions
    assert max(class_node_positions) < min(subclass_positions)
