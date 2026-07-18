from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from neo4j import GraphDatabase

from app.ontology.registry import OntologyRegistry

SCHEMA_QUERIES = (
    "CREATE CONSTRAINT ontology_id_unique IF NOT EXISTS FOR (n:OntologyEntity) REQUIRE n.ontologyId IS UNIQUE",
    "CREATE INDEX ontology_external_id IF NOT EXISTS FOR (n:OntologyEntity) ON (n.externalId)",
    "CREATE INDEX ontology_term_name IF NOT EXISTS FOR (n:OntologyTerm) ON (n.localName)",
)


def initialize_graph(driver: Any, registry: OntologyRegistry) -> None:
    for query in SCHEMA_QUERIES:
        driver.execute_query(query)

    for term in registry.classes.values():
        driver.execute_query(
            "MERGE (term:OntologyTerm:OWLClass {iri: $iri}) "
            "SET term.localName = $name, term.termType = 'Class', term.topClass = $top_class",
            iri=str(term.iri),
            name=term.name,
            top_class=term.top_class,
        )

    for term in registry.classes.values():
        for parent in term.parents:
            driver.execute_query(
                "MATCH (child:OWLClass {iri: $child_iri}) "
                "MATCH (parent:OWLClass {localName: $parent_name}) "
                "MERGE (child)-[:RDFS_SUBCLASS_OF]->(parent)",
                child_iri=str(term.iri),
                parent_name=parent,
            )

    for term in registry.data_properties.values():
        driver.execute_query(
            "MERGE (term:OntologyTerm:OWLDataProperty {iri: $iri}) "
            "SET term.localName = $name, term.termType = 'DataProperty', "
            "term.domain = $domain, term.range = $range",
            iri=str(term.iri),
            name=term.name,
            domain=term.domain,
            range=term.range,
        )

    for term in registry.object_properties.values():
        driver.execute_query(
            "MERGE (term:OntologyTerm:OWLObjectProperty {iri: $iri}) "
            "SET term.localName = $name, term.termType = 'ObjectProperty', "
            "term.domain = $domain, term.range = $range, term.inverse = $inverse",
            iri=str(term.iri),
            name=term.name,
            domain=term.domain,
            range=term.range,
            inverse=term.inverse,
        )

    for rule in registry.rules.values():
        driver.execute_query(
            "MERGE (rule:OntologyTerm:SWRLRule {iri: $iri}) "
            "SET rule.localName = $rule_id, rule.termType = 'SWRLRule', "
            "rule.mappingKey = $mapping_key, rule.enabled = $enabled, "
            "rule.threshold = $threshold, rule.windowDays = $window_days",
            iri=str(rule.iri),
            rule_id=rule.rule_id,
            mapping_key=rule.mapping_key,
            enabled=rule.enabled,
            threshold=rule.threshold,
            window_days=rule.window_days,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize Neo4j from the OWL ontology")
    parser.add_argument("--ontology", type=Path, default=Path("ontology/domain.ttl"))
    parser.add_argument("--uri", default="bolt://localhost:7687")
    parser.add_argument("--user", default="neo4j")
    parser.add_argument("--password", required=True)
    args = parser.parse_args()

    registry = OntologyRegistry.load(args.ontology)
    with GraphDatabase.driver(args.uri, auth=(args.user, args.password)) as driver:
        driver.verify_connectivity()
        initialize_graph(driver, registry)


if __name__ == "__main__":
    main()
