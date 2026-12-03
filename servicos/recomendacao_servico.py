"""Serviço de recomendação: monta o contexto, usa a Factory e devolve o resultado.

Fluxo:
1. lê os favoritos e a watchlist do usuário;
2. escolhe a base da sugestão (favoritos, watchlist ou nenhuma);
3. carrega o catálogo (cada filme traz seus gêneros), a disponibilidade por filme
   e o menor preço mensal de cada streaming;
4. monta o ContextoRecomendacao com as duas listas;
5. cria o Recomendador pela Factory e devolve o ranking junto com a base usada.

A lógica da recomendação fica no Body escolhido pela Factory; este módulo só
prepara os dados e entrega o resultado.
"""

from pathlib import Path

from dados.conexao import CAMINHO_BANCO
from fabricas import criar_fonte_de_filmes, criar_recomendador
from models.contexto_recomendacao import (
    BASE_FAVORITOS,
    BASE_WATCHLIST,
    MIN_FAVORITOS,
    MIN_WATCHLIST,
    ContextoRecomendacao,
    ResultadoRecomendacao,
    StreamingRecomendado,
)
from models.plano import Plano
from servicos.favoritos_servico import listar_favoritos
from servicos.streamings_servico import listar_streamings_com_planos
from servicos.watchlist_servico import listar_watchlist

# TODO (H7): ler planos e preços reais do banco.
_PLANOS_EXEMPLO = [("Básico (exemplo)", 20.0), ("Padrão (exemplo)", 40.0)]


def escolher_base(favoritos: list, watchlist: list) -> str | None:
    """Escolhe a base da recomendação pela regra da Sprint 3.

    Favoritos têm prioridade quando as duas listas atingem o mínimo. Até a
    sugestão combinada chegar na Sprint 4, o caso "os dois" usa favoritos.
    """
    if len(favoritos) >= MIN_FAVORITOS:
        return BASE_FAVORITOS
    if len(watchlist) >= MIN_WATCHLIST:
        return BASE_WATCHLIST
    return None


def recomendar(
    usuario_id: int, caminho: Path = CAMINHO_BANCO
) -> ResultadoRecomendacao:
    """Devolve o ranking e a base usada para montá-lo."""
    favoritos = listar_favoritos(usuario_id, caminho)
    watchlist = listar_watchlist(usuario_id, caminho)
    base = escolher_base(favoritos, watchlist)
    if base is None:
        return ResultadoRecomendacao([], None)

    fonte = criar_fonte_de_filmes()
    catalogo = fonte.listar_filmes()
    contexto = ContextoRecomendacao(
        usuario_id=usuario_id,
        favoritos=favoritos,
        watchlist=watchlist,
        catalogo=catalogo,
        disponibilidade={filme.id: fonte.streamings_do_filme(filme.id) for filme in catalogo},
        precos=_precos_dos_streamings(caminho),
    )
    ranking = criar_recomendador(base).recomendar(contexto)
    return ResultadoRecomendacao(ranking, base)


def _precos_dos_streamings(caminho: Path) -> dict[str, float]:
    """Menor preço mensal de cada streaming cadastrado, pelo nome."""
    return {
        streaming.nome: min(plano.preco_mensal for plano in streaming.planos)
        for streaming in listar_streamings_com_planos(caminho)
        if streaming.planos
    }


def planos_do_streaming(nome_streaming: str) -> list[Plano]:
    """Planos FICTÍCIOS de um streaming, usados só enquanto a H7 não chega."""
    streaming_id = sum(map(ord, nome_streaming))  # id estável só para os objetos de exemplo
    return [
        Plano(id=streaming_id * 10 + i, streaming_id=streaming_id, nome=nome, preco_mensal=preco)
        for i, (nome, preco) in enumerate(_PLANOS_EXEMPLO)
    ]


__all__ = [
    "BASE_FAVORITOS",
    "BASE_WATCHLIST",
    "MIN_FAVORITOS",
    "MIN_WATCHLIST",
    "ResultadoRecomendacao",
    "StreamingRecomendado",
    "escolher_base",
    "planos_do_streaming",
    "recomendar",
]
