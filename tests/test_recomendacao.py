import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from streamlit.testing.v1 import AppTest

from dados.carga_inicial import garantir_streamings_e_planos, garantir_usuario_demo
from dados.conexao import inicializar_banco
from fontes.fonte_de_filmes import FonteDeFilmes
from fontes.fonte_local import FonteLocal
from models.contexto_recomendacao import (
    BASE_FAVORITOS,
    BASE_WATCHLIST,
    MIN_FAVORITOS,
    MIN_WATCHLIST,
    ResultadoRecomendacao,
)
from servicos.favoritos_servico import marcar_favorito
from servicos.recomendacao_servico import planos_do_streaming, recomendar
from servicos.watchlist_servico import adicionar_a_watchlist
from ui.componentes import formatar_pontuacao, formatar_preco


def _banco_de_teste(tmp_path: Path) -> tuple[int, Path]:
    caminho = tmp_path / "recomendacao.db"
    inicializar_banco(caminho)
    usuario_id, _ = garantir_usuario_demo(caminho)
    return usuario_id, caminho


def _catalogo_de_teste():
    return {
        "filmes": [
            {
                "id": 1,
                "titulo": "The Godfather",
                "ano": 1972,
                "generos": ["Crime", "Drama"],
                "streamings": ["Paramount+"],
            },
            {
                "id": 2,
                "titulo": "The Dark Knight",
                "ano": 2008,
                "generos": ["Crime", "Thriller"],
                "streamings": ["Prime Video", "Max"],
            },
            {
                "id": 3,
                "titulo": "The Dark Knight Rises",
                "ano": 2012,
                "generos": ["Crime", "Thriller"],
                "streamings": ["Prime Video"],
            },
            {
                "id": 4,
                "titulo": "Batman Begins",
                "ano": 2005,
                "generos": ["Crime"],
                "streamings": ["Max"],
            },
        ]
    }


def _usar_catalogo_de_teste(servico, monkeypatch, tmp_path):
    caminho = tmp_path / "catalogo.json"
    caminho.write_text(json.dumps(_catalogo_de_teste()), encoding="utf-8")
    monkeypatch.setattr(
        servico, "criar_fonte_de_filmes", lambda: FonteDeFilmes(FonteLocal(caminho))
    )


# --- Serviço de recomendação ---

def test_menos_de_tres_favoritos_nao_recomenda(tmp_path):
    usuario_id, caminho = _banco_de_teste(tmp_path)
    marcar_favorito(usuario_id, 1, caminho)
    marcar_favorito(usuario_id, 3, caminho)
    resultado = recomendar(usuario_id, caminho)
    assert resultado.ranking == []
    assert resultado.base is None


def test_recomenda_com_o_catalogo_da_fonte_e_a_regra_do_genero_favorito(tmp_path, monkeypatch):
    import servicos.recomendacao_servico as servico

    usuario_id, caminho = _banco_de_teste(tmp_path)
    # Os três favoritos têm "Crime": a fonte informa 2 filmes do gênero na
    # Prime Video e na Max, e 1 na Paramount+.
    for filme_id in (1, 2, 3):
        marcar_favorito(usuario_id, filme_id, caminho)
    _usar_catalogo_de_teste(servico, monkeypatch, tmp_path)

    resultado = servico.recomendar(usuario_id, caminho)

    assert resultado.base == BASE_FAVORITOS
    assert [(item.nome, item.pontuacao) for item in resultado.ranking] == [
        ("Prime Video", 2.0),
        ("Max", 2.0),
        ("Paramount+", 1.0),
    ]
    assert resultado.ranking[0].generos_principais == ["Crime"]
    assert "The Dark Knight" in resultado.ranking[0].filmes_compativeis
    assert "Batman Begins" not in resultado.ranking[0].filmes_compativeis


def test_servico_monta_contexto_e_chama_a_factory(tmp_path, monkeypatch):
    import servicos.recomendacao_servico as servico
    from models.contexto_recomendacao import StreamingRecomendado

    usuario_id, caminho = _banco_de_teste(tmp_path)
    for filme_id in (1, 2, 3):
        marcar_favorito(usuario_id, filme_id, caminho)
    _usar_catalogo_de_teste(servico, monkeypatch, tmp_path)

    capturado = {}

    class RecomendadorFalso:
        def recomendar(self, contexto):
            capturado["contexto"] = contexto
            return [StreamingRecomendado(nome="Prime Video", pontuacao=2.0)]

    def criar_recomendador_falso(tipo):
        capturado["tipo"] = tipo
        return RecomendadorFalso()

    monkeypatch.setattr(servico, "criar_recomendador", criar_recomendador_falso)

    resultado = servico.recomendar(usuario_id, caminho)
    assert resultado.ranking[0].nome == "Prime Video"
    assert resultado.base == BASE_FAVORITOS
    assert capturado["tipo"] == "favoritos"

    contexto = capturado["contexto"]
    assert contexto.usuario_id == usuario_id
    assert [f.id for f in contexto.favoritos] == [3, 2, 1]  # mais recentes primeiro
    assert contexto.watchlist == []
    assert all(f.generos for f in contexto.catalogo)
    assert contexto.disponibilidade[1] == ["Paramount+"]
    assert contexto.disponibilidade[2] == ["Prime Video", "Max"]
    assert isinstance(contexto.precos, dict)


def test_servico_usa_watchlist_quando_favoritos_nao_chegam_ao_minimo(tmp_path, monkeypatch):
    import servicos.recomendacao_servico as servico

    usuario_id, caminho = _banco_de_teste(tmp_path)
    # Menos de MIN_FAVORITOS favoritos, mas watchlist suficiente.
    for filme_id in (1, 2):
        marcar_favorito(usuario_id, filme_id, caminho)
    for filme_id in (1, 2, 4):
        adicionar_a_watchlist(usuario_id, filme_id, caminho)
    _usar_catalogo_de_teste(servico, monkeypatch, tmp_path)

    resultado = servico.recomendar(usuario_id, caminho)

    assert resultado.base == BASE_WATCHLIST
    # Max cobre 2 filmes da watchlist (2 e 4); Prime Video (2) e Paramount+ (1)
    # cobrem 1 cada.
    assert [(item.nome, item.pontuacao) for item in resultado.ranking] == [
        ("Max", 2.0),
        ("Prime Video", 1.0),
        ("Paramount+", 1.0),
    ]


def test_servico_usa_favoritos_quando_as_duas_listas_atingem_o_minimo(tmp_path, monkeypatch):
    import servicos.recomendacao_servico as servico

    usuario_id, caminho = _banco_de_teste(tmp_path)
    for filme_id in (1, 2, 3):
        marcar_favorito(usuario_id, filme_id, caminho)
    for filme_id in (1, 2, 4):
        adicionar_a_watchlist(usuario_id, filme_id, caminho)
    _usar_catalogo_de_teste(servico, monkeypatch, tmp_path)

    resultado = servico.recomendar(usuario_id, caminho)

    # Até a sugestão combinada existir (Sprint 4), o caso "os dois" usa favoritos.
    assert resultado.base == BASE_FAVORITOS


def test_servico_informa_o_menor_preco_de_cada_streaming(tmp_path, monkeypatch):
    import servicos.recomendacao_servico as servico
    from dados.conexao import obter_conexao

    usuario_id, caminho = _banco_de_teste(tmp_path)
    for filme_id in (1, 2, 4):
        adicionar_a_watchlist(usuario_id, filme_id, caminho)
    with obter_conexao(caminho) as conexao:
        conexao.execute("INSERT INTO streamings (nome) VALUES ('Max')")
        streaming_id = conexao.execute(
            "SELECT id FROM streamings WHERE nome = 'Max'"
        ).fetchone()["id"]
        conexao.executemany(
            "INSERT INTO planos (streaming_id, nome, preco_mensal) VALUES (?, ?, ?)",
            [
                (streaming_id, "Básico", 29.9),
                (streaming_id, "Premium", 49.9),
            ],
        )
    _usar_catalogo_de_teste(servico, monkeypatch, tmp_path)

    resultado = servico.recomendar(usuario_id, caminho)

    assert resultado.base == BASE_WATCHLIST
    assert resultado.ranking[0].nome == "Max"
    assert resultado.ranking[0].preco_mensal == 29.9


def test_escolher_base_respeita_o_minimo_de_cada_lista():
    from servicos.recomendacao_servico import escolher_base

    assert escolher_base([], []) is None
    assert escolher_base([1, 2], [1, 2]) is None
    assert escolher_base([1, 2, 3], [1, 2]) == BASE_FAVORITOS
    assert escolher_base([1, 2], [1, 2, 3]) == BASE_WATCHLIST
    assert escolher_base([1, 2, 3], [1, 2, 3]) == BASE_FAVORITOS


def test_planos_do_streaming_devolve_planos_reais_do_banco(tmp_path):
    _, caminho = _banco_de_teste(tmp_path)
    garantir_streamings_e_planos(caminho)

    planos = planos_do_streaming("Max", caminho)
    assert planos
    assert all("(exemplo)" not in p.nome for p in planos)
    assert all(p.conferido_em is not None for p in planos)
    assert [p.preco_mensal for p in planos] == sorted(p.preco_mensal for p in planos)
    assert planos_do_streaming("Streaming Inexistente", caminho) == []


# --- Formatação ---

def test_formatar_preco_no_padrao_brasileiro():
    assert formatar_preco(39.9) == "R$ 39,90"
    assert formatar_preco(1234.5) == "R$ 1.234,50"


def test_formatar_pontuacao_com_virgula():
    assert formatar_pontuacao(2.0) == "2,0"
    assert formatar_pontuacao(3.25) == "3,2"


# --- Tela (H3.5) ---
# As funções abaixo rodam dentro do AppTest. Elas substituem os favoritos, o
# recomendador e os planos por valores fixos, para a tela não depender do banco.

def _tela_sem_favoritos():
    import streamlit as st

    import ui.recomendacoes as tela

    tela.listar_favoritos = lambda usuario_id: []
    tela.listar_watchlist = lambda usuario_id: []
    st.session_state["usuario_id"] = (1, "teste")
    tela.renderizar()


def _tela_com_menos_de_tres_favoritos():
    import streamlit as st

    import ui.recomendacoes as tela
    from models.filme import Filme

    tela.listar_favoritos = lambda usuario_id: [
        Filme(id=1, titulo="The Godfather"),
        Filme(id=2, titulo="The Dark Knight"),
    ]
    tela.listar_watchlist = lambda usuario_id: []
    st.session_state["usuario_id"] = (1, "teste")
    tela.renderizar()


def _tela_com_favoritos():
    import streamlit as st
    from datetime import date

    import ui.recomendacoes as tela
    from models.contexto_recomendacao import (
        BASE_FAVORITOS,
        ResultadoRecomendacao,
        StreamingRecomendado,
    )
    from models.filme import Filme
    from models.plano import Plano

    tela.listar_favoritos = lambda usuario_id: [
        Filme(id=1, titulo="The Godfather"),
        Filme(id=2, titulo="The Dark Knight"),
        Filme(id=3, titulo="The Dark Knight Rises"),
    ]
    tela.listar_watchlist = lambda usuario_id: []
    tela.recomendar = lambda usuario_id: ResultadoRecomendacao(
        ranking=[
            StreamingRecomendado(
                nome="Prime Video",
                pontuacao=4.0,
                filmes_compativeis=["The Dark Knight", "The Batman"],
                generos_principais=["Crime"],
            )
        ],
        base=BASE_FAVORITOS,
    )
    tela.planos_do_streaming = lambda nome: [
        Plano(1, 1, "Básico", 29.9, date(2026, 11, 10)),
        Plano(2, 1, "Premium", 55.9),
    ]
    st.session_state["usuario_id"] = (1, "teste")
    tela.renderizar()


def _textos_html(app: AppTest) -> str:
    return " ".join(str(el.proto) for el in app.get("html"))


def test_tela_sem_favoritos_mostra_estado_vazio():
    app = AppTest.from_function(_tela_sem_favoritos, default_timeout=15)
    app.run()
    assert not app.exception
    assert [b.label for b in app.button] == ["Buscar filmes"]
    assert "Nenhum favorito ainda" in _textos_html(app)
    assert f"Adicione mais {MIN_FAVORITOS}" in _textos_html(app)


def test_tela_com_menos_de_tres_favoritos_nao_tem_botao_de_recomendar():
    app = AppTest.from_function(_tela_com_menos_de_tres_favoritos, default_timeout=15)
    app.run()
    assert not app.exception
    assert [b.label for b in app.button] == ["Buscar filmes"]
    html = _textos_html(app)
    assert "Faltam favoritos" in html
    assert "Adicione mais 1" in html


def test_tela_recomenda_e_mostra_planos_com_preco_e_data():
    app = AppTest.from_function(_tela_com_favoritos, default_timeout=15)
    app.run()
    assert not app.exception
    assert "Prime Video" not in _textos_html(app)  # nada é mostrado antes de clicar

    app.button(key="recomendar").click().run()
    assert not app.exception

    html = _textos_html(app)
    assert "Prime Video" in html and "4,0" in html and "filmes do gênero" in html
    assert "Gênero favorito: Crime" in html
    assert "Filmes desse gênero: The Dark Knight, The Batman" in html
    assert "R$ 29,90" in html and "conferido em 10/11/2026" in html
    assert "data de conferência não informada" in html
