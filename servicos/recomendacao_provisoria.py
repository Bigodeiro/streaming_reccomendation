"""Compatibilidade: a ponte provisória virou o serviço definitivo.

Use `servicos.recomendacao_servico`. Este módulo continua exportando as mesmas
funções para não quebrar quem ainda importa o caminho antigo.
"""

from servicos.recomendacao_servico import (  # noqa: F401
    BASE_FAVORITOS,
    BASE_WATCHLIST,
    MIN_FAVORITOS,
    MIN_WATCHLIST,
    ResultadoRecomendacao,
    escolher_base,
    planos_do_streaming,
    recomendar,
)

__all__ = [
    "BASE_FAVORITOS",
    "BASE_WATCHLIST",
    "MIN_FAVORITOS",
    "MIN_WATCHLIST",
    "ResultadoRecomendacao",
    "escolher_base",
    "planos_do_streaming",
    "recomendar",
]
