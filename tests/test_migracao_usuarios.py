import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados.carga_inicial import garantir_usuario_demo

SCHEMA_ANTIGO = """
CREATE TABLE usuarios (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE
);

CREATE TABLE favoritos (
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    filme_id   INTEGER NOT NULL,
    criado_em  TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (usuario_id, filme_id)
);

CREATE TABLE watchlist (
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    filme_id   INTEGER NOT NULL,
    criado_em  TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (usuario_id, filme_id)
);

INSERT INTO usuarios (nome) VALUES ('Jow');
INSERT INTO favoritos (usuario_id, filme_id) VALUES (1, 7);
INSERT INTO watchlist (usuario_id, filme_id) VALUES (1, 8);
"""


def _criar_banco_antigo(caminho: Path) -> None:
    with sqlite3.connect(caminho) as conexao:
        conexao.executescript(SCHEMA_ANTIGO)


def test_migra_usuarios_antigos_preservando_id_e_listas(tmp_path):
    caminho = tmp_path / "antigo.db"
    _criar_banco_antigo(caminho)

    usuario_id, nome = garantir_usuario_demo(caminho)

    assert (usuario_id, nome) == (1, "Jow")
    with sqlite3.connect(caminho) as conexao:
        conexao.row_factory = sqlite3.Row
        usuario = conexao.execute(
            "SELECT * FROM usuarios WHERE id = ?", (usuario_id,)
        ).fetchone()
        assert usuario["email"] == "demo@streaming.local"
        assert usuario["senha_hash"]
        assert usuario["pergunta_seguranca"]
        assert usuario["resposta_hash"]
        assert usuario["criado_em"]

        assert (
            conexao.execute(
                "SELECT COUNT(*) FROM favoritos WHERE usuario_id = ?", (usuario_id,)
            ).fetchone()[0]
            == 1
        )
        assert (
            conexao.execute(
                "SELECT COUNT(*) FROM watchlist WHERE usuario_id = ?", (usuario_id,)
            ).fetchone()[0]
            == 1
        )


def test_migracao_e_idempotente(tmp_path):
    caminho = tmp_path / "antigo.db"
    _criar_banco_antigo(caminho)

    assert garantir_usuario_demo(caminho) == (1, "Jow")
    assert garantir_usuario_demo(caminho) == (1, "Jow")

    with sqlite3.connect(caminho) as conexao:
        assert conexao.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 1
