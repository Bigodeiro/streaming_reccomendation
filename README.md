# Streaming Recommendation

**Streaming Recommendation** é uma aplicação web que ajuda o usuário a escolher em qual serviço de streaming vale a pena assinar. A partir dos filmes que ele já assistiu e dos que deseja assistir, o sistema indica as plataformas mais adequadas ao seu gosto e apresenta os planos e valores de cada uma.

## Repositório

O código-fonte do projeto está disponível no GitHub: [Bigodeiro/streaming_reccomendation](https://github.com/Bigodeiro/streaming_reccomendation)

## Ideia geral do projeto

Hoje existem muitos serviços de streaming, cada um com um catálogo e vários planos de preço. Escolher qual assinar costuma ser difícil e caro.

A ideia do projeto é resolver isso a partir do gosto do próprio usuário: ele marca os filmes que **já viu** e os que **quer ver**, e o sistema indica **quais streamings valem mais a pena** para ele, mostrando também os **planos disponíveis** de cada um.

## Descrição geral do sistema

O sistema é uma aplicação web em que o usuário:

1. Cria uma conta, faz login e pode recuperar a senha pela pergunta de segurança.
2. Busca filmes por título e marca títulos como **favoritos** (já viu e gostou) ou adiciona à **watchlist** (quer ver).
3. Gerencia suas listas (visualizar e remover filmes dos favoritos e da watchlist).
4. Recebe recomendações de streaming com base nas suas listas e consulta os planos e preços disponíveis.

### Como a recomendação funciona

A recomendação é **baseada em conteúdo** e serve como **apoio à decisão**: ela não promete que o usuário vai gostar de um serviço, apenas mostra onde há mais títulos compatíveis com o que ele escolheu e quanto custa assinar.

O sistema decide automaticamente qual base usar (mínimo de **3 filmes** em uma das listas):

- **Por favoritos (`RecomendaPorFavoritos`):** identifica o gênero mais frequente entre os favoritos, conta quantos filmes desse gênero estão disponíveis em cada streaming do catálogo e monta o ranking do serviço com mais títulos para o com menos.
- **Por watchlist (`RecomendaPorWatchlist`):** quando a watchlist atinge o mínimo (e favoritos ainda não), conta quantos filmes da watchlist cada streaming cobre e ordena pela maior cobertura, exibindo também o menor preço mensal.

Não usamos filtragem colaborativa (comparar usuários entre si), porque o projeto não tem uma base de usuários e avaliações para isso. Os detalhes estão em [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md).

### Estado atual

O projeto é desenvolvido em sprints de duas semanas (planejamento em [`docs/sprints.md`](docs/sprints.md)):

- **Sprint 1 (concluída):** arquitetura base, catálogo local, busca de filmes por título, favoritos e lista de favoritos.
- **Sprint 2 (concluída):** recomendação com base nos favoritos e cadastro de streamings, planos e preços no banco.
- **Sprint 3 (concluída):** cadastro, login e recuperação de senha (com hash e sal), watchlist, remoção de itens das listas e recomendação automática por favoritos ou watchlist.
- **Sprint 4:** testes, ajustes finais, integração na `main` e apresentação.

### Funcionalidades (histórias de usuário)

| Código | Funcionalidade | Prioridade | Status |
|--------|----------------|------------|--------|
| H1 | Autenticação de usuário (cadastro, login e recuperar senha) | Alta | Implementada |
| H2 | Marcar mídia como favorita | Alta | Implementada |
| H3 | Recomendação com base nos favoritos | Alta | Implementada |
| H4 | Marcar mídia para a watchlist | Alta | Implementada |
| H5 | Recomendação com base na watchlist (seleção automática) | Média | Implementada |
| H6 | Buscar filmes por título | Alta | Implementada |
| H7 | Ver planos e preços dos streamings recomendados | Alta | Implementada |
| H8 | Ver minhas listas (favoritos e watchlist) | Média | Implementada |
| H9 | Remover filme dos favoritos ou da watchlist | Média | Implementada |
| H10 | Ver detalhes de um filme | Média | Trabalho futuro |
| H11 | Administrador: cadastrar e atualizar streamings e planos | Média | Trabalho futuro |
| H12 | Filtrar recomendações por faixa de preço | Baixa | Trabalho futuro |
| H13 | Comparar planos de streamings | Baixa | Trabalho futuro |
| H14 | Editar perfil | Baixa | Trabalho futuro |

## Tecnologias

| Camada | Tecnologia |
|--------|------------|
| Front-end | Streamlit |
| Back-end | Python (arquitetura em camadas, Handle/Body e Factory) |
| Banco de dados | SQLite3 |
| Segurança / Autenticação | `hashlib` (PBKDF2-HMAC-SHA256) com sal aleatório (`secrets`) e comparação segura (`hmac`) |
| Fonte de dados dos filmes | Catálogo local em JSON (`fontes/filmes_local.json`), gerado a partir da Streaming Availability API |
| Fonte de dados dos planos e preços | Dados fixos cadastrados no banco, conferidos nos sites oficiais de cada streaming |
| Testes | pytest |
| Execução | Local |

### Fonte de dados

Os filmes, com seus gêneros e os streamings em que estão disponíveis no Brasil, vêm de um **catálogo local em JSON**. Ele é gerado pelos scripts em `scripts/` (`atualizar_catalogo.py` e `construcao_inicial.py`), que consultam a Streaming Availability API. Assim, o app abre rápido e funciona sem internet e sem chave de API.

Os **planos e preços** são dados fixos, carregados no banco ao iniciar o app. Cada preço guarda a data em que foi conferido no site do streaming, porque esses valores mudam com frequência. Os preços considerados são os mensais, sem promoções.

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate          # no Windows (PowerShell): .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Na primeira execução, o app cria automaticamente o banco `dados/streaming.db` e carrega os streamings, planos e preços. A partir da tela inicial, basta criar uma conta e fazer login.

Para rodar os testes:

```bash
python -m pytest -q
```

## Documentação

- [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md): estrutura do código, padrões de projeto, autenticação e critério de recomendação
- [`docs/sprints.md`](docs/sprints.md): planejamento e histórico das sprints
- [`docs/relatorio.pdf`](docs/relatorio.pdf)

## Equipe

Jouberth, Cauã, João Pedro, Enzo

## Quadro Kanban

O acompanhamento das tarefas é feito no quadro Kanban do projeto:

**[Kanban - Streaming Recommendation](https://github.com/users/Bigodeiro/projects/1)**.
