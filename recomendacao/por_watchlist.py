"""Estratégia de recomendação a partir da watchlist (H5.1).

Regra da Sprint 3:
1. A recomendação só acontece com pelo menos MIN_WATCHLIST filmes na watchlist.
2. Para cada filme da watchlist, olhamos em quais streamings ele está disponível.
3. A pontuação de um streaming é quantos filmes da watchlist ele cobre.
4. O ranking vai do serviço que cobre mais filmes para o que cobre menos.
   Em empate, vale a ordem em que o serviço apareceu na watchlist.
5. Quando o contexto informa os preços, cada item também traz o menor preço mensal.
"""

from collections import Counter, defaultdict

from models.contexto_recomendacao import (
    MIN_WATCHLIST,
    ContextoRecomendacao,
    StreamingRecomendado,
)
from recomendacao.corpo_recomendacao import CorpoRecomendacao


class RecomendaPorWatchlist(CorpoRecomendacao):
    """Body concreto do padrão Bridge para recomendação baseada na watchlist."""

    def recomendar(self, contexto: ContextoRecomendacao) -> list[StreamingRecomendado]:
        if len(contexto.watchlist) < MIN_WATCHLIST:
            return []

        # Contagem de filmes da watchlist cobertos por streaming. A ordem de
        # inserção (a da watchlist) desempata serviços com a mesma cobertura.
        quantidade_por_streaming: Counter[str] = Counter()
        filmes_por_streaming: dict[str, list[str]] = defaultdict(list)
        for filme in contexto.watchlist:
            for streaming in contexto.disponibilidade.get(filme.id, []):
                quantidade_por_streaming[streaming] += 1
                filmes_por_streaming[streaming].append(filme.titulo)

        return [
            StreamingRecomendado(
                nome=streaming,
                pontuacao=float(quantidade),
                filmes_compativeis=filmes_por_streaming[streaming],
                preco_mensal=contexto.precos.get(streaming),
            )
            for streaming, quantidade in quantidade_por_streaming.most_common()
        ]
