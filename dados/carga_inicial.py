from dados.conexao import CAMINHO_BANCO, obter_conexao

NOME_USUARIO_DEMO = "Jow"
EMAIL_USUARIO_DEMO = "demo@streaming.local"

# Preço mensal em reais, sem promoções nem combos. Conferir nos sites oficiais.
DATA_CONFERENCIA = "2026-11-24"  # ajuste para o dia em que você conferir de fato

CATALOGO_STREAMINGS = {
    "Netflix": [
        ("Padrão com anúncios", 25.90),
        ("Padrão", 51.90),
        ("Premium", 71.90),
    ],
    "Max": [
        ("Básico com anúncios", 29.90),
        ("Standard", 44.90),
        ("Platinum", 55.90),
    ],
    "Prime Video": [
        ("Com anúncios", 19.90),
        ("Sem anúncios", 29.90),
    ],
    "Disney+": [
        ("Padrão com anúncios", 29.90),
        ("Padrão", 49.90),
        ("Premium", 69.90),
    ],
    "Apple TV+": [
        ("Mensal", 34.90),
    ],
    "Paramount+": [
        ("Padrão", 34.90),
        ("Premium", 44.90),
    ],
    "Crunchyroll": [
        ("Fan", 19.90),
        ("Mega Fan", 24.90),
    ],
    "Mubi": [
        ("Mensal", 34.90),  # CONFERIR: fontes divergem (R$ 27,90 x R$ 34,90)
    ],
    "Globoplay": [
        ("Padrão com anúncios", 29.90),
        ("Premium", 39.90),
    ],
}


# Schema atual de usuarios. Bancos criados antes da H1.1 só tinham id e nome;
# a migração abaixo reconstrói a tabela sem perder o id nem os favoritos.
_SCHEMA_USUARIOS = """
CREATE TABLE usuarios (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    nome               TEXT NOT NULL,
    email              TEXT NOT NULL UNIQUE,
    senha_hash         TEXT NOT NULL,
    pergunta_seguranca TEXT NOT NULL,
    resposta_hash      TEXT NOT NULL,
    criado_em          TEXT NOT NULL DEFAULT (datetime('now'))
)
"""

_COLUNAS_USUARIOS = (
    "email",
    "senha_hash",
    "pergunta_seguranca",
    "resposta_hash",
    "criado_em",
)


def _migrar_usuarios_antigos(conexao) -> None:
    """Atualiza a tabela usuarios antiga preservando ids e listas do usuário."""
    colunas = {
        linha["name"] for linha in conexao.execute("PRAGMA table_info(usuarios)")
    }
    if not colunas or set(_COLUNAS_USUARIOS) <= colunas:
        return

    antigos = conexao.execute("SELECT id, nome FROM usuarios").fetchall()
    # Desliga as FKs para o DROP TABLE não apagar favoritos/watchlist em cascata.
    conexao.execute("PRAGMA foreign_keys = OFF")
    try:
        conexao.execute("BEGIN")
        conexao.execute("DROP TABLE IF EXISTS usuarios_novo")
        conexao.execute(_SCHEMA_USUARIOS.replace("TABLE usuarios", "TABLE usuarios_novo"))
        for linha in antigos:
            email = (
                EMAIL_USUARIO_DEMO
                if linha["nome"] == NOME_USUARIO_DEMO
                else f"usuario{linha['id']}@streaming.local"
            )
            conexao.execute(
                """
                INSERT INTO usuarios_novo
                    (id, nome, email, senha_hash, pergunta_seguranca, resposta_hash)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    linha["id"],
                    linha["nome"],
                    email,
                    "demo$demo",
                    "Conta de demonstração",
                    "demo$demo",
                ),
            )
        conexao.execute("DROP TABLE usuarios")
        conexao.execute("ALTER TABLE usuarios_novo RENAME TO usuarios")
        conexao.execute("COMMIT")
    except Exception:
        conexao.execute("ROLLBACK")
        raise
    finally:
        conexao.execute("PRAGMA foreign_keys = ON")


def garantir_usuario_demo(caminho=CAMINHO_BANCO) -> tuple:
    # Perfil simulado usado até a autenticação real (H1.2). Devolve o id e o nome.
    with obter_conexao(caminho) as conexao:
        _migrar_usuarios_antigos(conexao)
        conexao.execute(
            """
            INSERT OR IGNORE INTO usuarios
                (nome, email, senha_hash, pergunta_seguranca, resposta_hash)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                NOME_USUARIO_DEMO,
                EMAIL_USUARIO_DEMO,
                "demo$demo",
                "Conta de demonstração",
                "demo$demo",
            ),
        )
        linha = conexao.execute(
            "SELECT id, nome FROM usuarios WHERE email = ?", (EMAIL_USUARIO_DEMO,)
        ).fetchone()
        return linha["id"], linha["nome"]


def garantir_streamings_e_planos(caminho=CAMINHO_BANCO) -> None:
    """Cadastra (ou atualiza) streamings e planos. Pode rodar quantas vezes quiser."""
    with obter_conexao(caminho) as conexao:
        for nome, planos in CATALOGO_STREAMINGS.items():
            conexao.execute("INSERT OR IGNORE INTO streamings (nome) VALUES (?)", (nome,))
            streaming_id = conexao.execute(
                "SELECT id FROM streamings WHERE nome = ?", (nome,)
            ).fetchone()["id"]
            for nome_plano, preco in planos:
                conexao.execute(
                    """
                    INSERT INTO planos (streaming_id, nome, preco_mensal, conferido_em)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT (streaming_id, nome) DO UPDATE SET
                        preco_mensal = excluded.preco_mensal,
                        conferido_em = excluded.conferido_em
                    """,
                    (streaming_id, nome_plano, preco, DATA_CONFERENCIA),
                )