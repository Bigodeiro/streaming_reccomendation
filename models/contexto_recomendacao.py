from dataclasses import dataclass, field
from typing import NamedTuple
from models.filme import Filme

# Regra de negócio da recomendação: só faz sentido recomendar a partir de 3 mídias.
MIN_FAVORITOS = 3
MIN_WATCHLIST = 3

BASE_FAVORITOS = "favoritos"
BASE_WATCHLIST = "watchlist"


@dataclass
class StreamingRecomendado:
    """Resultado da recomendação para um serviço de streaming."""

    nome: str
    pontuacao: float
    filmes_compativeis: list[str] = field(default_factory=list)
    generos_principais: list[str] = field(default_factory=list)
    # Menor mensalidade encontrada para o streaming, quando o contexto a informa.
    preco_mensal: float | None = None

    @property
    def custo_mensal(self) -> float | None:
        """Apelido legível para o preço usado pela recomendação por watchlist."""
        return self.preco_mensal


class ResultadoRecomendacao(NamedTuple):
    """Ranking devolvido pelo serviço e a base usada para montá-lo."""

    ranking: list[StreamingRecomendado]
    base: str | None


@dataclass
class ContextoRecomendacao:
    """Contrato de entrada para os corpos de recomendação (Handle/Body).

    Isola completamente os algoritmos de recomendação do banco de dados e APIs
    externas, garantindo testabilidade e divisão limpa entre as tarefas (H3.3 e H3.4).
    """

    usuario_id: int
    # Filmes que o usuário marcou como favoritos (cada um traz seus gêneros).
    favoritos: list[Filme] = field(default_factory=list)
    # Filmes que o usuário salvou para assistir depois.
    watchlist: list[Filme] = field(default_factory=list)
    # Catálogo completo: cada Filme traz os gêneros usados para achar o gênero favorito.
    catalogo: list[Filme] = field(default_factory=list)
    # Mapeamento filme_id -> lista de nomes de streaming onde o filme está disponível.
    disponibilidade: dict[int, list[str]] = field(default_factory=dict)
    # Mapeamento nome do streaming -> menor preço mensal conhecido.
    precos: dict[str, float] = field(default_factory=dict)
