"""Persistence adapters for ontology facts and operation ledgers."""

from app.repositories.graph import Neo4jGraphRepository

__all__ = ["Neo4jGraphRepository"]
