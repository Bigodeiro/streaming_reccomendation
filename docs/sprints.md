# Planejamento das Sprints — Streaming Recommendation

## 1. Equipe e Papéis

| Integrante | Papel |
|------------|-------|
| Jouberth | Desenvolvedor |
| Cauã | Desenvolvedor |
| João Pedro | Desenvolvedor |
| Enzo | Desenvolvedor |

## 2. Calendário e Milestones

Duração de cada sprint: 2 semanas.

| Sprint | Início | Fim | Objetivo | Status | Milestone |
|--------|--------|-----|----------|--------|-----------|
| 1 | 22/10/2026 | 04/11/2026 | Usuário consegue buscar filmes, marcar como favoritos, ver a lista de favoritos e remover filmes dela | Concluída | [Sprint 1](https://github.com/Bigodeiro/streaming_reccomendation/milestone/2) |
| 2 | 05/11/2026 | 18/11/2026 | Usuário recebe recomendação de streamings com base nos seus favoritos e consulta os planos e preços de cada um | Concluída | [Sprint 2](https://github.com/Bigodeiro/streaming_reccomendation/milestone/3) |
| 3 | 19/11/2026 | 02/12/2026 | Usuário consegue criar conta, fazer login e recuperar senha, adicionar filmes à watchlist e receber recomendações também com base nela | Concluída | [Sprint 3](https://github.com/Bigodeiro/streaming_reccomendation/milestone/4) |
| 4 | 03/12/2026 | 16/12/2026 | Testes, correções, atualização da documentação e apresentação final | Em andamento | [Sprint 4](https://github.com/Bigodeiro/streaming_reccomendation/milestone/5) |

Todos os milestones: <https://github.com/Bigodeiro/streaming_reccomendation/milestones>

---

## 3. Backlog por Sprint

### Sprint 1 — Concluída ([milestone](https://github.com/Bigodeiro/streaming_reccomendation/milestone/2))

Histórias entregues: **H2** (`#7`) e **H6** (`#17`).

| História | Tarefa | Responsável | Issue | Status |
|----------|--------|-------------|-------|--------|
| H2.1 | Definir as tecnologias e arquitetura | Jouberth | #11 | Concluída |
| H2.2 | Dados do catálogo de filmes | João Pedro | #12 | Concluída |
| H2.3 | Tela de busca e de resultados | Cauã | #13 | Concluída |
| H2.4 | Marcar favorito e mostrar lista | Enzo | #14 | Concluída |
| H6 | Buscar filmes | Equipe | #17 | Concluída |

### Sprint 2 — Concluída ([milestone](https://github.com/Bigodeiro/streaming_reccomendation/milestone/3))

Histórias entregues: **H3** (`#8`) e **H7** (`#18`).

| História | Tarefa | Responsável | Issue | Status |
|----------|--------|-------------|-------|--------|
| H3.1 | Cadastrar streamings, planos e preços | João Pedro | #32 | Concluída |
| H3.2 | Gêneros e disponibilidade na fonte de filmes | Enzo | #33 | Concluída |
| H3.3 | Serviço de recomendação | Enzo | #34 | Concluída |
| H3.4 | Lógica de recomendação por favoritos | Jouberth | #35 | Concluída |
| H3.5 | Tela de recomendações com planos e preços (H7) | Cauã | #36 | Concluída |
| H3.6 | Documentação da sprint | João Pedro | #37 | Concluída |
| H3.7 | Integração e testes do fluxo completo | Cauã | #38 | Concluída |

### Sprint 3 — Concluída ([milestone](https://github.com/Bigodeiro/streaming_reccomendation/milestone/4))

Histórias entregues: **H1** (`#6`), **H4** (`#9`), **H5** (`#10`) e **H9** (`#20`).

| História | Tarefa | Responsável | Issue | Status |
|----------|--------|-------------|-------|--------|
| H1.1 | Cadastro, login e criptografia | Jouberth | #53 | Concluída |
| H1.2 | Telas de cadastro e login, com sessão | João Pedro | #54 | Concluída |
| H1.3 | Lógica recuperar senha | Jouberth | #55 | Concluída |
| H1.3 | Tela recuperar senha | João Pedro | #56 | Concluída |
| H4.1 | Armazenar e consultar a watchlist | Enzo | #46 | Concluída |
| H4.2 | Botão "Quero ver" nos resultados | Enzo | #47 | Concluída |
| H4.3 | Tela da watchlist | Enzo | #48 | Concluída |
| H5.1 | Lógica de sugestão por watchlist | Enzo | #50 | Concluída |
| H5.2 | Sugestão automática | Enzo | #51 | Concluída |
| H9.1 | Remover filme dos favoritos e da watchlist | Enzo | #49 | Concluída |

### Sprint 4 — Em andamento ([milestone](https://github.com/Bigodeiro/streaming_reccomendation/milestone/5))

Foco em testes, correções finais, revisão da documentação, integração na `main` e preparação da apresentação final.

### Product Backlog (trabalhos futuros)

Itens deixados fora do escopo do MVP para trabalhos futuros:

* **H5.3:** Sugestão combinada (favoritos + watchlist) (#52)
* **H10:** Ver detalhes de um filme
* **H11:** Cadastrar/Atualizar streamings e planos (#22)
* **H12:** Filtrar as recomendações por faixa de preço (#23)
* **H13:** Comparar os planos de streamings (#24)
* **H14:** Editar perfil
