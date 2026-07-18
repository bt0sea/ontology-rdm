from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Any

from rdflib import OWL, RDF, RDFS, XSD, Graph, URIRef
from rdflib.collection import Collection

from app.ontology.terms import RDM, SWRL, TOP_CLASSES


class UnknownOntologyTerm(ValueError):
    """Raised when application input names a term absent from the ontology."""

    def __init__(self, kind: str, name: str) -> None:
        self.kind = kind
        self.name = name
        super().__init__(f"Unknown ontology {kind}: {name}")


@dataclass(frozen=True, slots=True)
class ClassTerm:
    name: str
    iri: URIRef
    parents: tuple[str, ...]
    top_class: str | None
    label: str | None
    union_members: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class DataPropertyTerm:
    name: str
    iri: URIRef
    domain: str
    range: str
    python_type: type[Any]
    functional: bool
    minimum: float | None = None
    maximum: float | None = None


@dataclass(frozen=True, slots=True)
class ObjectPropertyTerm:
    name: str
    iri: URIRef
    domain: str
    range: str
    inverse: str
    functional: bool
    irreflexive: bool


@dataclass(frozen=True, slots=True)
class RuleTerm:
    rule_id: str
    iri: URIRef
    mapping_key: str
    enabled: bool
    severity: str
    threshold: float
    secondary_threshold: float | None
    tertiary_threshold: float | None
    window_days: int


def _local_name(value: object) -> str:
    text = str(value)
    return text.rsplit("#", maxsplit=1)[-1].rsplit("/", maxsplit=1)[-1]


def _python_type(graph: Graph, range_iri: URIRef) -> type[Any]:
    base = range_iri
    definition = graph.value(range_iri, OWL.equivalentClass)
    if definition is not None:
        restricted_base = graph.value(definition, OWL.onDatatype)
        if isinstance(restricted_base, URIRef):
            base = restricted_base
        elif graph.value(definition, OWL.oneOf) is not None:
            return str

    return {
        XSD.boolean: bool,
        XSD.date: date,
        XSD.dateTime: datetime,
        XSD.decimal: float,
        XSD.double: float,
        XSD.float: float,
        XSD.integer: int,
        XSD.nonNegativeInteger: int,
        XSD.long: int,
        XSD.string: str,
        XSD.anyURI: str,
    }.get(base, str)


def _numeric_bounds(graph: Graph, range_iri: URIRef) -> tuple[float | None, float | None]:
    definition = graph.value(range_iri, OWL.equivalentClass)
    restrictions_head = graph.value(definition, OWL.withRestrictions)
    if restrictions_head is None:
        return None, None

    minimum: float | None = None
    maximum: float | None = None
    for restriction in Collection(graph, restrictions_head):
        min_value = graph.value(restriction, XSD.minInclusive)
        max_value = graph.value(restriction, XSD.maxInclusive)
        if min_value is not None:
            minimum = float(str(min_value))
        if max_value is not None:
            maximum = float(str(max_value))
    return minimum, maximum


class OntologyRegistry:
    """Immutable, application-friendly view of the OWL domain ontology."""

    def __init__(
        self,
        *,
        graph: Graph,
        classes: Mapping[str, ClassTerm],
        data_properties: Mapping[str, DataPropertyTerm],
        object_properties: Mapping[str, ObjectPropertyTerm],
        rules: Mapping[str, RuleTerm],
    ) -> None:
        self.graph = graph
        self.classes = MappingProxyType(dict(classes))
        self.data_properties = MappingProxyType(dict(data_properties))
        self.object_properties = MappingProxyType(dict(object_properties))
        self.rules = MappingProxyType(dict(rules))
        self.business_class_names = frozenset(name for name, term in classes.items() if term.top_class in TOP_CLASSES)

    @classmethod
    def load(cls, path: str | Path) -> OntologyRegistry:
        graph = Graph().parse(Path(path), format="turtle")
        class_iris = {
            iri
            for iri in graph.subjects(RDF.type, OWL.Class)
            if isinstance(iri, URIRef) and str(iri).startswith(str(RDM))
        }
        parent_map = {
            _local_name(iri): tuple(
                _local_name(parent) for parent in graph.objects(iri, RDFS.subClassOf) if isinstance(parent, URIRef)
            )
            for iri in class_iris
        }

        def resolve_top(name: str, seen: frozenset[str] = frozenset()) -> str | None:
            if name in TOP_CLASSES:
                return name
            if name in seen:
                return None
            for parent in parent_map.get(name, ()):
                top_class = resolve_top(parent, seen | {name})
                if top_class is not None:
                    return top_class
            return None

        classes: dict[str, ClassTerm] = {}
        for class_iri in class_iris:
            definition = graph.value(class_iri, OWL.equivalentClass)
            union_head = graph.value(definition, OWL.unionOf)
            classes[_local_name(class_iri)] = ClassTerm(
                name=_local_name(class_iri),
                iri=class_iri,
                parents=parent_map[_local_name(class_iri)],
                top_class=resolve_top(_local_name(class_iri)),
                label=(str(graph.value(class_iri, RDFS.label)) if graph.value(class_iri, RDFS.label) else None),
                union_members=(
                    tuple(_local_name(member) for member in Collection(graph, union_head))
                    if union_head is not None
                    else ()
                ),
            )

        data_properties: dict[str, DataPropertyTerm] = {}
        for iri in graph.subjects(RDF.type, OWL.DatatypeProperty):
            if not isinstance(iri, URIRef) or not str(iri).startswith(str(RDM)):
                continue
            domain = graph.value(iri, RDFS.domain)
            range_iri = graph.value(iri, RDFS.range)
            if not isinstance(domain, URIRef) or not isinstance(range_iri, URIRef):
                raise ValueError(f"Data property {_local_name(iri)} needs named domain/range")
            minimum, maximum = _numeric_bounds(graph, range_iri)
            name = _local_name(iri)
            data_properties[name] = DataPropertyTerm(
                name=name,
                iri=iri,
                domain=_local_name(domain),
                range=_local_name(range_iri),
                python_type=_python_type(graph, range_iri),
                functional=(iri, RDF.type, OWL.FunctionalProperty) in graph,
                minimum=minimum,
                maximum=maximum,
            )

        object_properties: dict[str, ObjectPropertyTerm] = {}
        for iri in graph.subjects(RDF.type, OWL.ObjectProperty):
            if not isinstance(iri, URIRef) or not str(iri).startswith(str(RDM)):
                continue
            domain = graph.value(iri, RDFS.domain)
            range_iri = graph.value(iri, RDFS.range)
            inverse = graph.value(iri, OWL.inverseOf)
            if not all(isinstance(value, URIRef) for value in (domain, range_iri, inverse)):
                raise ValueError(f"Object property {_local_name(iri)} needs named domain/range/inverse")
            name = _local_name(iri)
            object_properties[name] = ObjectPropertyTerm(
                name=name,
                iri=iri,
                domain=_local_name(domain),
                range=_local_name(range_iri),
                inverse=_local_name(inverse),
                functional=(iri, RDF.type, OWL.FunctionalProperty) in graph,
                irreflexive=(iri, RDF.type, OWL.IrreflexiveProperty) in graph,
            )

        rules: dict[str, RuleTerm] = {}
        for iri in graph.subjects(RDF.type, SWRL.Imp):
            if not isinstance(iri, URIRef):
                continue
            rule_id = str(graph.value(iri, RDM.ruleId))
            secondary = graph.value(iri, RDM.secondaryThreshold)
            tertiary = graph.value(iri, RDM.tertiaryThreshold)
            rules[rule_id] = RuleTerm(
                rule_id=rule_id,
                iri=iri,
                mapping_key=str(graph.value(iri, RDM.mappingKey)),
                enabled=bool(graph.value(iri, RDM.enabled).toPython()),  # type: ignore[union-attr]
                severity=str(graph.value(iri, RDM.severity)),
                threshold=float(str(graph.value(iri, RDM.thresholdValue))),
                secondary_threshold=float(str(secondary)) if secondary is not None else None,
                tertiary_threshold=float(str(tertiary)) if tertiary is not None else None,
                window_days=int(str(graph.value(iri, RDM.windowDays))),
            )

        return cls(
            graph=graph,
            classes=classes,
            data_properties=data_properties,
            object_properties=object_properties,
            rules=rules,
        )

    def class_term(self, name: str) -> ClassTerm:
        try:
            return self.classes[name]
        except KeyError as error:
            raise UnknownOntologyTerm("class", name) from error

    def data_property(self, name: str) -> DataPropertyTerm:
        try:
            return self.data_properties[name]
        except KeyError as error:
            raise UnknownOntologyTerm("data property", name) from error

    def object_property(self, name: str) -> ObjectPropertyTerm:
        try:
            return self.object_properties[name]
        except KeyError as error:
            raise UnknownOntologyTerm("object property", name) from error

    def rule(self, rule_id: str) -> RuleTerm:
        try:
            return self.rules[rule_id]
        except KeyError as error:
            raise UnknownOntologyTerm("rule", rule_id) from error

    def has_data_property(self, name: str) -> bool:
        return name in self.data_properties

    def labels_match_class(self, labels: set[str], expected_class: str) -> bool:
        """Return whether Neo4j labels satisfy a named or OWL union class."""

        if expected_class in labels:
            return True
        term = self.class_term(expected_class)
        definition = self.graph.value(term.iri, OWL.equivalentClass)
        union_head = self.graph.value(definition, OWL.unionOf)
        if union_head is None:
            return False
        return any(_local_name(member) in labels for member in Collection(self.graph, union_head))

    def labels_for_business_class(self, class_name: str) -> set[str]:
        term = self.class_term(class_name)
        if term.top_class is None:
            raise UnknownOntologyTerm("business class", class_name)
        return {"OntologyEntity", term.top_class, term.name}
