"""Páginas do app. Ficam aqui para que uma tela possa levar a outra com st.switch_page."""

import streamlit as st

from ui import autenticacao, busca, listas, recomendacoes, recuperar_senha

PAGINA_BUSCA = st.Page(
    busca.renderizar, title="Buscar", icon=":material/search:", url_path="busca", default=True
)
PAGINA_LISTAS = st.Page(
    listas.renderizar, title="Minhas listas", icon=":material/favorite:", url_path="listas"
)
PAGINA_RECOMENDACOES = st.Page(
    recomendacoes.renderizar,
    title="Recomendações",
    icon=":material/auto_awesome:",
    url_path="recomendacoes",
)

PAGINA_CONTA = st.Page(
    autenticacao.renderizar_conta,
    title="Conta",
    icon=":material/account_circle:",
    url_path="conta",
)
PAGINA_ENTRAR = st.Page(
    autenticacao.renderizar_entrada,
    title="Entrar",
    icon=":material/login:",
    url_path="entrar",
    default=True,
)

PAGINA_RECUPERAR_SENHA = st.Page(
    recuperar_senha.renderizar,
    title="Recuperar senha",
    icon=":material/lock_reset:",
    url_path="recuperar-senha",
)

# Quem está logado vê o app; quem não está só vê as páginas de entrada.
PAGINAS = [PAGINA_BUSCA, PAGINA_LISTAS, PAGINA_RECOMENDACOES, PAGINA_CONTA]
PAGINAS_DESLOGADO = [PAGINA_ENTRAR, PAGINA_RECUPERAR_SENHA]
