"""Minhas listas (H8/H9, H4.3, DESIGN.md 5.3).

Mostra os favoritos e a watchlist em abas, cada uma com o botão "Remover".
"""

import streamlit as st

from models.filme import Filme
from servicos.favoritos_servico import listar_favoritos, remover_favorito
from servicos.watchlist_servico import listar_watchlist, remover_da_watchlist
from ui.componentes import botao_buscar_filmes, cartao_filme
from ui.identidade import cabecalho, estado_vazio, rodape, titulo_pagina


def renderizar() -> None:
    cabecalho(compacto=True)
    titulo_pagina("Minhas listas", "Filmes favoritos e títulos para assistir depois")

    usuario_id = st.session_state["usuario_id"][0]
    favoritos = listar_favoritos(usuario_id)
    watchlist = listar_watchlist(usuario_id)

    if not favoritos and not watchlist:
        with st.container(border=True):
            estado_vazio(
                "bookmark_border",
                "Suas listas estão vazias",
                "Busque um título e favorite-o ou salve-o na watchlist para encontrá-lo aqui depois.",
            )
            botao_buscar_filmes("listas_buscar_filmes")
    else:
        aba_favoritos, aba_watchlist = st.tabs(
            [f"Favoritos ({len(favoritos)})", f"Watchlist ({len(watchlist)})"]
        )
        with aba_favoritos:
            _mostrar_favoritos(usuario_id, favoritos)
        with aba_watchlist:
            _mostrar_watchlist(usuario_id, watchlist)

    rodape()


def _mostrar_favoritos(usuario_id: int, filmes: list[Filme]) -> None:
    if not filmes:
        estado_vazio(
            "favorite_border",
            "Nenhum favorito",
            "Favorite um filme para encontrá-lo aqui depois.",
        )
        return

    sufixo = "s" if len(filmes) > 1 else ""
    st.caption(f"Favoritos · {len(filmes)} filme{sufixo}")
    for filme in filmes:
        cartao_filme(
            filme,
            "listas_favoritos",
            acoes=lambda f=filme: _botao_remover_favorito(usuario_id, f),
        )


def _mostrar_watchlist(usuario_id: int, filmes: list[Filme]) -> None:
    if not filmes:
        estado_vazio(
            "bookmark_border",
            "Watchlist vazia",
            "Você ainda não salvou títulos para assistir depois.",
        )
        return

    sufixo = "s" if len(filmes) > 1 else ""
    st.caption(f"Watchlist · {len(filmes)} filme{sufixo}")
    for filme in filmes:
        cartao_filme(
            filme,
            "listas_watchlist",
            acoes=lambda f=filme: _botao_remover_watchlist(usuario_id, f),
        )


def _botao_remover_favorito(usuario_id: int, filme: Filme) -> None:
    if st.button(
        "Remover",
        key=f"lista_remover_fav_{filme.id}",
        icon=":material/delete:",
        type="tertiary",
        help="Remover dos favoritos",
    ):
        remover_favorito(usuario_id, filme.id)
        st.rerun()


def _botao_remover_watchlist(usuario_id: int, filme: Filme) -> None:
    if st.button(
        "Remover",
        key=f"lista_remover_watch_{filme.id}",
        icon=":material/delete:",
        type="tertiary",
        help="Remover da watchlist",
    ):
        remover_da_watchlist(usuario_id, filme.id)
        st.rerun()
