from pathlib import Path

from dados.conexao import CAMINHO_BANCO, obter_conexao
from fabricas import criar_fonte_de_filmes
from models.filme import Filme


def adicionar_a_watchlist(
    usuario_id: int, filme_id: int, caminho: Path = CAMINHO_BANCO
) -> None:
    """Grava o filme na watchlist do usuário (H4.1)."""
    with obter_conexao(caminho) as conexao:
        conexao.execute(
            "INSERT OR IGNORE INTO watchlist (usuario_id, filme_id) VALUES (?, ?)",
            (usuario_id, filme_id),
        )


def listar_watchlist(usuario_id: int, caminho: Path = CAMINHO_BANCO) -> list[Filme]:
    """Lê os ids da watchlist e devolve os filmes correspondentes da fonte (H4.1)."""
    with obter_conexao(caminho) as conexao:
        ids = [
            linha["filme_id"]
            for linha in conexao.execute(
                """SELECT filme_id FROM watchlist
                   WHERE usuario_id = ?
                   ORDER BY criado_em DESC, rowid DESC""",
                (usuario_id,),
            ).fetchall()
        ]

    fonte = criar_fonte_de_filmes()
    filmes = (fonte.obter_filme(filme_id) for filme_id in ids)
    return [filme for filme in filmes if filme is not None]


# Nomes alternativos mantidos como apelidos para a mesma operação.
adicionar_na_watchlist = adicionar_a_watchlist
adicionar_watchlist = adicionar_a_watchlist
