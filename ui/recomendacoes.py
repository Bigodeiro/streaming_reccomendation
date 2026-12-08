"""Tela de recomendações (H3.5 / H5.2 / H7, DESIGN.md 4.7, 4.8 e 5.4).

A tela só exibe o ranking devolvido pelo serviço de recomendação e os planos de
cada streaming. O serviço escolhe a base (favoritos ou watchlist) e a tela apenas
mostra qual foi usada. Não recalcula nada.
"""

from html import escape

import streamlit as st

from models.contexto_recomendacao import (
    BASE_WATCHLIST,
    MIN_FAVORITOS,
    MIN_WATCHLIST,
    ResultadoRecomendacao,
    StreamingRecomendado,
)
from models.plano import Plano
from servicos.favoritos_servico import listar_favoritos
from servicos.recomendacao_servico import planos_do_streaming, recomendar
from servicos.watchlist_servico import listar_watchlist
from ui.componentes import botao_buscar_filmes, formatar_pontuacao, formatar_preco
from ui.identidade import cabecalho, estado_vazio, rodape, titulo_pagina

PLANOS_DE_EXEMPLO = False
CHAVE_RESULTADO = "recomendacao"
MAX_FILMES_SUGERIDOS = 5


def renderizar() -> None:
    cabecalho(compacto=True)
    titulo_pagina(
        "Recomendações",
        "Compare os serviços com base nos filmes que você favoritou ou salvou na watchlist.",
    )

    usuario_id = st.session_state["usuario_id"][0]
    favoritos = listar_favoritos(usuario_id)
    watchlist = listar_watchlist(usuario_id)

    if len(favoritos) < MIN_FAVORITOS and len(watchlist) < MIN_WATCHLIST:
        _estado_favoritos_insuficientes(len(favoritos))
        rodape()
        return

    if PLANOS_DE_EXEMPLO:
        st.warning(
            "Os planos e preços abaixo são fictícios. Os valores reais chegam com a H7.",
            icon=":material/construction:",
        )

    ids_favoritos = tuple(f.id for f in favoritos)
    ids_watchlist = tuple(f.id for f in watchlist)
    salvo = st.session_state.get(CHAVE_RESULTADO)
    if salvo and (salvo[0] != ids_favoritos or salvo[1] != ids_watchlist):
        # As listas mudaram desde a última recomendação: o resultado antigo não vale mais.
        st.session_state.pop(CHAVE_RESULTADO)
        salvo = None

    if st.button("Recomendar serviços", key="recomendar", icon=":material/auto_awesome:", type="primary"):
        with st.spinner("Recomendando…"):
            try:
                resultado = recomendar(usuario_id)
            except Exception:
                st.error(
                    "Não foi possível gerar recomendações agora. Seus favoritos continuam salvos.",
                    icon=":material/error:",
                )
                rodape()
                return
        st.session_state[CHAVE_RESULTADO] = (ids_favoritos, ids_watchlist, resultado)
        salvo = st.session_state[CHAVE_RESULTADO]

    if salvo:
        _mostrar_ranking(salvo[2])
    elif len(favoritos) >= MIN_FAVORITOS:
        st.caption(
            f"Você já tem {len(favoritos)} favoritos. A recomendação usa o gênero mais "
            "frequente entre eles para ordenar os serviços."
        )
    else:
        st.caption(
            f"Você já tem {len(watchlist)} filmes na watchlist. A recomendação usa quais "
            "serviços cobrem mais títulos que você quer ver."
        )

    rodape()


def _estado_favoritos_insuficientes(quantidade: int) -> None:
    """Estado vazio (4.5) quando o mínimo de favoritos ainda não foi atingido."""
    st.session_state.pop(CHAVE_RESULTADO, None)
    faltam = MIN_FAVORITOS - quantidade
    titulo = "Nenhum favorito ainda" if quantidade == 0 else "Faltam favoritos"
    texto = (
        f"A recomendação começa com {MIN_FAVORITOS} filmes favoritos. "
        f"Adicione mais {faltam} para liberar os serviços recomendados."
    )
    with st.container(border=True):
        estado_vazio("favorite", titulo, texto)
        botao_buscar_filmes("recomendacoes_buscar_filmes")


def _mostrar_ranking(resultado: ResultadoRecomendacao) -> None:
    recomendados = resultado.ranking
    usa_watchlist = resultado.base == BASE_WATCHLIST

    if not recomendados:
        if usa_watchlist:
            mensagem = (
                "Não encontramos filmes da sua watchlist nos serviços cadastrados. "
                "Salve outros títulos e tente de novo."
            )
        else:
            mensagem = (
                "Não encontramos filmes do seu gênero favorito nos serviços cadastrados. "
                "Favorite filmes de outros gêneros e tente de novo."
            )
        st.info(mensagem, icon=":material/search_off:")
        return

    if usa_watchlist:
        legenda = (
            "Serviços ordenados pela quantidade de filmes da sua watchlist que eles cobrem. "
            "Quem cobre mais títulos que você quer ver vem primeiro."
        )
    else:
        legenda = (
            "Serviços ordenados pela quantidade de filmes do seu gênero favorito. "
            "Quem tem mais títulos desse gênero vem primeiro."
        )
    st.html(f'<p class="qs-results-caption">{legenda}</p>')

    base = "watchlist" if usa_watchlist else "favoritos"
    st.caption(f"Base da recomendação: {base}.")

    for posicao, item in enumerate(recomendados, 1):
        with st.container(border=True, key=f"qs-card-rank-{posicao}"):
            st.html(_html_item(posicao, item, planos_do_streaming(item.nome), usa_watchlist))


def _html_item(
    posicao: int, item: StreamingRecomendado, planos: list[Plano], usa_watchlist: bool = False
) -> str:
    if usa_watchlist:
        rotulo_quantidade = "filme da watchlist" if item.pontuacao == 1 else "filmes da watchlist"
    else:
        rotulo_quantidade = "filme do gênero" if item.pontuacao == 1 else "filmes do gênero"
    partes = [
        '<div class="qs-rank"><div class="qs-rank-head">',
        f'<span class="qs-rank-pos" aria-label="Posição {posicao}">{posicao}º</span>',
        f'<span class="qs-rank-nome">{escape(item.nome)}</span>',
        f'<span class="qs-afinidade"><strong>{formatar_pontuacao(item.pontuacao)}</strong>'
        f"<span>{rotulo_quantidade}</span></span>",
        "</div>",
    ]

    if item.generos_principais:
        generos = ", ".join(escape(g) for g in item.generos_principais)
        partes.append(f'<p class="qs-rank-favs">Gênero favorito: {generos}</p>')

    if item.filmes_compativeis:
        titulos = [escape(t) for t in item.filmes_compativeis[:MAX_FILMES_SUGERIDOS]]
        restantes = len(item.filmes_compativeis) - len(titulos)
        extra = f" e mais {restantes}" if restantes > 0 else ""
        rotulo_filmes = "Filmes da watchlist" if usa_watchlist else "Filmes desse gênero"
        partes.append(
            f'<p class="qs-rank-favs">{rotulo_filmes}: {", ".join(titulos)}{extra}</p>'
        )

    partes.append('<div class="qs-rotulo">Planos</div>')
    partes.append(_html_planos(planos))
    partes.append("</div>")
    return "".join(partes)


def _html_planos(planos: list[Plano]) -> str:
    if not planos:
        return '<span class="qs-meta">Planos e preços não informados.</span>'

    linhas = []
    for plano in sorted(planos, key=lambda p: p.preco_mensal):
        if plano.conferido_em:
            meta = f"conferido em {plano.conferido_em:%d/%m/%Y}"
        else:
            meta = "data de conferência não informada"
        linhas.append(
            '<li class="qs-plano">'
            f'<span class="qs-plano-nome">{escape(plano.nome)}</span>'
            f'<span class="qs-price">{formatar_preco(plano.preco_mensal)}<span class="qs-price-period">/mês</span></span>'
            f'<span class="qs-price-meta">{meta}</span>'
            "</li>"
        )
    return f'<ul class="qs-planos">{"".join(linhas)}</ul>'
