from pathlib import Path

from app.models.entities import ENTITY_MODEL_BY_CLASS
from app.ontology.registry import OntologyRegistry


def test_every_business_class_has_exactly_one_model() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    assert registry.business_class_names == set(ENTITY_MODEL_BY_CLASS)


def test_every_model_field_maps_to_ontology() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    metadata_fields = {"ontologyClass"}

    for class_name, model in ENTITY_MODEL_BY_CLASS.items():
        for field_name, field in model.model_fields.items():
            alias = field.alias or field_name
            if alias not in metadata_fields:
                assert registry.has_data_property(alias), f"{class_name}.{alias}"
