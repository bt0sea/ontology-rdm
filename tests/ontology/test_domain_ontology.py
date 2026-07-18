from pathlib import Path

import pytest
from rdflib import OWL, RDF, RDFS, XSD, BNode, Graph, Literal, Namespace
from rdflib.collection import Collection

RDM = Namespace("https://w3id.org/rdm/ontology#")
SWRL = Namespace("http://www.w3.org/2003/11/swrl#")

TOP_CLASSES = {
    "ResearchPersonnel",
    "Project",
    "DevelopmentTask",
    "Defect",
    "DevelopmentArtifact",
    "DevelopmentResource",
    "Milestone",
}

SUBCLASSES = {
    "Developer",
    "TestEngineer",
    "Architect",
    "DevOpsEngineer",
    "TechnicalManager",
    "ProductProject",
    "PlatformProject",
    "MaintenanceProject",
    "RequirementTask",
    "DesignTask",
    "CodingTask",
    "TestingTask",
    "ReviewTask",
    "DefectFixTask",
    "FunctionalDefect",
    "PerformanceDefect",
    "SecurityDefect",
    "CompatibilityDefect",
    "CodeCommit",
    "MergeRequest",
    "ReviewRecord",
    "TestReport",
    "BuildArtifact",
    "TechnicalDocument",
    "ReleasePackage",
    "WorkLog",
    "WorkloadWarning",
    "TaskRiskAssessment",
    "QualityAssessment",
    "EfficiencyMetric",
    "SourceRepository",
    "DevelopmentEnvironment",
    "TestEnvironment",
    "TechnologyStack",
    "ComputeResource",
    "DevelopmentTool",
    "SprintMilestone",
    "ReleaseMilestone",
    "DeliveryMilestone",
}

OBJECT_PROPERTIES = {
    "belongsToProject",
    "hasProjectItem",
    "memberOfProject",
    "hasProjectMember",
    "assignedTo",
    "worksOnTask",
    "primaryAssignedTo",
    "primaryResponsibleFor",
    "reviews",
    "reviewedBy",
    "produces",
    "createdBy",
    "dependsOn",
    "isDependencyOf",
    "blocks",
    "blockedBy",
    "requiresResource",
    "requiredByTask",
    "targetsMilestone",
    "hasMilestoneTask",
    "reportsDefect",
    "reportedBy",
    "affectsTask",
    "hasDefect",
    "fixedByTask",
    "fixesDefect",
    "evidencedByArtifact",
    "isEvidenceFor",
    "recordsWorkFor",
    "hasWorkLog",
    "hasArtifact",
    "artifactForTask",
    "assessesEntity",
    "hasAssessment",
}

RULE_MAPPERS = {
    "RDM-R001": "weekly_overload",
    "RDM-R002": "parallel_primary_tasks",
    "RDM-R003": "overdue_task",
    "RDM-R004": "blocked_task",
    "RDM-R005": "missing_resource",
    "RDM-R006": "low_coverage",
    "RDM-R007": "high_defect_density",
    "RDM-R008": "milestone_risk",
    "RDM-R009": "missing_review",
    "RDM-R010": "high_efficiency",
}


@pytest.fixture(scope="module")
def graph() -> Graph:
    path = Path(__file__).parents[2] / "ontology" / "domain.ttl"
    return Graph().parse(path, format="turtle")


def local_names(graph: Graph, rdf_type: object) -> set[str]:
    return {
        str(subject).split("#")[-1]
        for subject in graph.subjects(RDF.type, rdf_type)
        if str(subject).startswith(str(RDM))
    }


def datatype_bounds(graph: Graph, property_name: str) -> tuple[float, float]:
    datatype = graph.value(RDM[property_name], RDFS.range)
    definition = graph.value(datatype, OWL.equivalentClass)
    restrictions = graph.value(definition, OWL.withRestrictions)
    assert isinstance(restrictions, BNode)
    values: dict[object, float] = {}
    for restriction in Collection(graph, restrictions):
        for predicate, value in graph.predicate_objects(restriction):
            if predicate in {XSD.minInclusive, XSD.maxInclusive}:
                values[predicate] = float(value)
    return values[XSD.minInclusive], values[XSD.maxInclusive]


def test_declares_complete_class_hierarchy(graph: Graph) -> None:
    classes = local_names(graph, OWL.Class)
    assert TOP_CLASSES <= classes
    assert SUBCLASSES <= classes


def test_top_classes_are_all_disjoint(graph: Graph) -> None:
    disjoint_nodes = list(graph.subjects(RDF.type, OWL.AllDisjointClasses))
    assert disjoint_nodes
    members = graph.value(disjoint_nodes[0], OWL.members)
    assert members is not None
    names = {str(value).split("#")[-1] for value in Collection(graph, members)}
    assert names == TOP_CLASSES


def test_object_properties_have_domain_range_and_inverse(graph: Graph) -> None:
    declared = local_names(graph, OWL.ObjectProperty)
    assert OBJECT_PROPERTIES <= declared
    for property_name in OBJECT_PROPERTIES:
        term = RDM[property_name]
        assert graph.value(term, RDFS.domain) is not None, property_name
        assert graph.value(term, RDFS.range) is not None, property_name
        assert graph.value(term, OWL.inverseOf) is not None, property_name


def test_numeric_axiom_ranges(graph: Graph) -> None:
    assert datatype_bounds(graph, "completionPercentage") == (0.0, 100.0)
    assert datatype_bounds(graph, "codeCoveragePercentage") == (0.0, 100.0)
    assert datatype_bounds(graph, "loggedHours") == (0.0, 24.0)


def test_unique_and_primary_assignee_axioms_exist(graph: Graph) -> None:
    key_list = graph.value(RDM.OntologyEntity, OWL.hasKey)
    assert key_list is not None
    assert list(Collection(graph, key_list)) == [RDM.ontologyId]

    restrictions = graph.objects(RDM.DevelopmentTask, RDFS.subClassOf)
    assert any(
        graph.value(item, OWL.onProperty) == RDM.primaryAssignedTo
        and int(graph.value(item, OWL.maxQualifiedCardinality) or -1) == 1
        for item in restrictions
    )


def test_defines_ten_configurable_swrl_rules(graph: Graph) -> None:
    rules = list(graph.subjects(RDF.type, SWRL.Imp))
    by_id = {str(graph.value(rule, RDM.ruleId)): rule for rule in rules}
    assert set(by_id) == set(RULE_MAPPERS)

    for rule_id, mapping_key in RULE_MAPPERS.items():
        rule = by_id[rule_id]
        assert str(graph.value(rule, RDM.mappingKey)) == mapping_key
        assert graph.value(rule, RDM.enabled) == Literal(True)
        assert graph.value(rule, RDM.severity) is not None
        assert graph.value(rule, RDM.thresholdValue) is not None
        assert graph.value(rule, SWRL.body) is not None
        assert graph.value(rule, SWRL.head) is not None
