import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fabricas import criar_recomendador
from models.contexto_recomendacao import MIN_WATCHLIST, ContextoRecomendacao
from models.filme import Filme
from recomendacao.por_watchlist import RecomendaPorWatchlist
from recomendacao.recomendador import Recomendador


def _criar_dados_teste():
    f1 = Filme(id=1, titulo="Interestelar", generos=["Ficção científica", "Drama"])
    f2 = Filme(id=2, titulo="Matrix", generos=["Ficção científica", "Ação"])
    f3 = Filme(id=3, titulo="Duna", generos=["Ficção científica", "Aventura"])
    f4 = Filme(id=4, titulo="O Poderoso Chefão", generos=["Crime", "Drama"])
    f5 = Filme(id=5, titulo="Superbad", generos=["Comédia"])

    catalogo = [f1, f2, f3, f4, f5]
    disponibilidade = {
        1: ["Max", "Netflix"],
        2: ["Max", "Prime Video"],
        3: ["Max", "Netflix"],
        4: ["Prime Video"],
        5: ["Netflix"],
    }
    precos = {"Max": 29.9, "Netflix": 39.9, "Prime Video": 19.9}
    return [f1, f2, f4], catalogo, disponibilidade, precos


def _contexto(watchlist, catalogo, disponibilidade, precos=None):
    return ContextoRecomendacao(
        usuario_id=1,
        watchlist=watchlist,
        catalogo=catalogo,
        disponibilidade=disponibilidade,
        precos=precos or {},
    )


def test_watchlist_e_cobertura_custo_e_ranking():
    watchlist, catalogo, disponibilidade, precos = _criar_dados_teste()
    # Max cobre 2 filmes da watchlist (Interestelar e Matrix); Prime Video cobre
    # 2 (Matrix e O Poderoso Chefão); Netflix cobre 1 (Interestelar).
    # A ordem dos serviços na watchlist desempata Max e Prime Video.

    ranking = RecomendaPorWatchlist().recomendar(
        _contexto(watchlist, catalogo, disponibilidade, precos)
    )

    assert [(item.nome, item.pontuacao) for item in ranking] == [
        ("Max", 2.0),
        ("Prime Video", 2.0),
        ("Netflix", 1.0),
    ]
    assert ranking[0].filmes_compativeis == ["Interestelar", "Matrix"]
    assert ranking[0].preco_mensal == 29.9
    assert ranking[0].custo_mensal == 29.9
    assert ranking[1].preco_mensal == 19.9
    assert ranking[2].filmes_compativeis == ["Interestelar"]


def test_watchlist_sem_precos_ainda_devolve_ranking_sem_custo():
    watchlist, catalogo, disponibilidade, _ = _criar_dados_teste()

    ranking = RecomendaPorWatchlist().recomendar(
        _contexto(watchlist, catalogo, disponibilidade)
    )

    assert ranking[0].nome == "Max"
    assert ranking[0].preco_mensal is None


def test_menos_de_tres_filmes_na_watchlist_nao_recomenda():
    watchlist, catalogo, disponibilidade, precos = _criar_dados_teste()

    assert MIN_WATCHLIST == 3
    contexto = _contexto(
        watchlist[: MIN_WATCHLIST - 1], catalogo, disponibilidade, precos
    )
    assert RecomendaPorWatchlist().recomendar(contexto) == []


def test_watchlist_sem_disponibilidade_retorna_vazio():
    watchlist, catalogo, _, precos = _criar_dados_teste()

    contexto = _contexto(watchlist, catalogo, {}, precos)
    assert RecomendaPorWatchlist().recomendar(contexto) == []


def test_integracao_handle_body_e_factory_da_watchlist():
    watchlist, catalogo, disponibilidade, precos = _criar_dados_teste()
    contexto = _contexto(watchlist, catalogo, disponibilidade, precos)

    handle = criar_recomendador("watchlist")
    assert isinstance(handle, Recomendador)
    assert isinstance(handle._corpo, RecomendaPorWatchlist)

    ranking = handle.recomendar(contexto)
    assert ranking[0].nome == "Max"
    assert ranking[0].pontuacao == 2.0
