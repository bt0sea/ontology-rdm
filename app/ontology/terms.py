from rdflib import Namespace

RDM = Namespace("https://w3id.org/rdm/ontology#")
SWRL = Namespace("http://www.w3.org/2003/11/swrl#")

TOP_CLASSES = frozenset(
    {
        "ResearchPersonnel",
        "Project",
        "DevelopmentTask",
        "Defect",
        "DevelopmentArtifact",
        "DevelopmentResource",
        "Milestone",
    }
)
