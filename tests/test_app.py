"""Testes de fumaça da interface: o app abre e a busca da home funciona."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from dados.carga_inicial import garantir_usuario_demo
from dados.conexao import inicializar_banco

CAMINHO_APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _abrir_app() -> AppTest:
    app = AppTest.from_file(CAMINHO_APP, default_timeout=15)
    inicializar_banco()
    app.session_state["usuario_id"] = garantir_usuario_demo()  # entra como o usuário de demonstração
    app.run()
    assert not app.exception
    return app


def test_home_abre_com_busca_vazia_e_exemplos_no_placeholder():
    app = _abrir_app()
    busca = app.text_input(key="termo_busca")
    assert busca.value == ""
    assert "The Dark Knight" in busca.placeholder


def test_busca_na_home_mostra_resultado_com_botoes_de_favorito_e_watchlist():
    app = _abrir_app()
    app.text_input(key="termo_busca").input("dark knight").run()
    assert not app.exception
    chaves = {b.key for b in app.button}
    assert {"busca_favoritar_2", "busca_remover_fav_2"} & chaves
    assert {"busca_watch_2", "busca_remover_watch_2"} & chaves


def _tela_listas_sem_favoritos():
    import sys
    from pathlib import Path

    import streamlit as st

    sys.path.insert(0, str(Path.cwd()))
    from dados.conexao import inicializar_banco
    from ui import listas
    from ui.identidade import aplicar_estilo

    inicializar_banco()
    st.session_state["usuario_id"] = (-1, "sem favoritos")  # id que nunca existe no banco
    aplicar_estilo()
    listas.renderizar()


def test_listas_vazia_mostra_acao_de_buscar():
    app = AppTest.from_function(_tela_listas_sem_favoritos, default_timeout=15)
    app.run()
    assert not app.exception
    assert [b.label for b in app.button] == ["Buscar filmes"]


def _tela_listas_com_watchlist():
    import sys
    from pathlib import Path

    import streamlit as st

    sys.path.insert(0, str(Path.cwd()))
    from models.filme import Filme
    from ui import listas
    from ui.identidade import aplicar_estilo

    listas.listar_favoritos = lambda usuario_id: []
    listas.listar_watchlist = lambda usuario_id: [
        Filme(id=2, titulo="The Dark Knight")
    ]
    st.session_state["usuario_id"] = (1, "teste")
    aplicar_estilo()
    listas.renderizar()


def test_listas_mostra_watchlist_com_botao_remover():
    app = AppTest.from_function(_tela_listas_com_watchlist, default_timeout=15)
    app.run()
    assert not app.exception
    assert "lista_remover_watch_2" in {b.key for b in app.button}
    html = " ".join(str(el.proto) for el in app.get("html"))
    assert "The Dark Knight" in html
