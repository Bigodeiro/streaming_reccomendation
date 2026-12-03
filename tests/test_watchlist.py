import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados.carga_inicial import garantir_usuario_demo
from dados.conexao import inicializar_banco
from servicos.watchlist_servico import (
    adicionar_a_watchlist,
    eh_na_watchlist,
    listar_watchlist,
    remover_da_watchlist,
)


def _banco_de_teste(tmp_path: Path) -> tuple[int, Path]:
    caminho = tmp_path / "watchlist.db"
    inicializar_banco(caminho)
    usuario_id, _ = garantir_usuario_demo(caminho)
    return usuario_id, caminho


def test_adicionar_e_listar_watchlist(tmp_path):
    usuario_id, caminho = _banco_de_teste(tmp_path)

    adicionar_a_watchlist(usuario_id, 1, caminho)
    adicionar_a_watchlist(usuario_id, 3, caminho)

    titulos = [filme.titulo for filme in listar_watchlist(usuario_id, caminho)]
    assert titulos == ["The Dark Knight Rises", "The Godfather"]


def test_adicionar_filme_duplicado_nao_repete(tmp_path):
    usuario_id, caminho = _banco_de_teste(tmp_path)

    adicionar_a_watchlist(usuario_id, 2, caminho)
    adicionar_a_watchlist(usuario_id, 2, caminho)

    assert [f.id for f in listar_watchlist(usuario_id, caminho)] == [2]


def test_listar_watchlist_ignora_ids_fora_do_catalogo(tmp_path):
    usuario_id, caminho = _banco_de_teste(tmp_path)

    adicionar_a_watchlist(usuario_id, 9999, caminho)
    adicionar_a_watchlist(usuario_id, 8, caminho)

    assert [f.titulo for f in listar_watchlist(usuario_id, caminho)] == ["Batman & Robin"]


def test_watchlist_e_por_usuario(tmp_path):
    usuario_id, caminho = _banco_de_teste(tmp_path)

    adicionar_a_watchlist(usuario_id, 5, caminho)

    assert listar_watchlist(usuario_id + 1, caminho) == []


def test_eh_na_watchlist(tmp_path):
    usuario_id, caminho = _banco_de_teste(tmp_path)

    assert not eh_na_watchlist(usuario_id, 5, caminho)
    adicionar_a_watchlist(usuario_id, 5, caminho)
    assert eh_na_watchlist(usuario_id, 5, caminho)
    assert not eh_na_watchlist(usuario_id, 6, caminho)


def test_remover_da_watchlist(tmp_path):
    usuario_id, caminho = _banco_de_teste(tmp_path)

    adicionar_a_watchlist(usuario_id, 1, caminho)
    adicionar_a_watchlist(usuario_id, 3, caminho)
    remover_da_watchlist(usuario_id, 1, caminho)

    assert [f.id for f in listar_watchlist(usuario_id, caminho)] == [3]
