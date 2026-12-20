from app.services.ia.demo import EvaluadorDemo, _detectar


def test_detecta_alias_y_tildes():
    assert _detectar("Manejo de Postgres, Node.js e INGLÉS avanzado") == {
        "PostgreSQL",
        "Node.js",
        "Inglés",
    }


def test_no_confunde_java_con_javascript():
    assert _detectar("Sé JavaScript") == {"JavaScript"}


def test_puntaje_proporcional():
    r = EvaluadorDemo().evaluar("Python y Docker", "Backend\nPython, Docker, AWS y Kubernetes")
    assert r.puntaje == 50
    assert r.habilidades_faltantes == ["AWS", "Kubernetes"]


def test_normaliza_url_de_render():
    from app.core.db import _normalizar_url

    assert _normalizar_url("postgres://u:c@h/db") == "postgresql+psycopg://u:c@h/db"
    assert _normalizar_url("postgresql://u:c@h/db") == "postgresql+psycopg://u:c@h/db"
    assert _normalizar_url("sqlite:///x.db") == "sqlite:///x.db"
