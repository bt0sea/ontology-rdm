from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from app.ontology.registry import OntologyRegistry


def test_health_returns_service_status() -> None:
    response = TestClient(create_app(run_lifespan=False)).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "ontology-rdm"}


def test_spa_routes_serve_frontend_without_shadowing_api(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<h1>RDM Frontend</h1>", encoding="utf-8")
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    client = TestClient(
        create_app(
            run_lifespan=False,
            registry=registry,
            frontend_dir=tmp_path,
        )
    )

    assert client.get("/").text == "<h1>RDM Frontend</h1>"
    assert client.get("/tasks/T-1").text == "<h1>RDM Frontend</h1>"
    assert client.get("/health").json()["status"] == "ok"
    metadata = client.get("/v1/ontology/metadata")
    assert metadata.status_code == 200
    assert metadata.headers["content-type"].startswith("application/json")
    assert client.get("/docs").status_code == 200
