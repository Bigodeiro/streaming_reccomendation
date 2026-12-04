"""Tela de recuperar senha pela pergunta de segurança (H1.3).

Usa só o serviço de autenticação: obter_pergunta (passo 1) e redefinir_senha (passo 2).
Quem chega aqui ainda não está logado; depois de redefinir, volta para a página de entrada.
"""

import streamlit as st

from servicos.autenticacao_servico import ErroAutenticacao, obter_pergunta, redefinir_senha
from ui.identidade import cabecalho, rodape, titulo_pagina

CHAVE_EMAIL = "recuperar_email"
CHAVE_SUCESSO = "recuperar_sucesso"


def renderizar() -> None:
    from ui.navegacao import PAGINA_ENTRAR  # import tardio: navegacao importa as telas

    cabecalho(compacto=True)
    titulo_pagina("Recuperar senha", "Responda sua pergunta de segurança para criar uma nova senha.")

    _, centro, _ = st.columns([1, 2, 1])
    with centro:
        if st.session_state.pop(CHAVE_SUCESSO, False):
            st.success("Senha redefinida. Agora você já pode entrar.", icon=":material/check_circle:")
        elif CHAVE_EMAIL in st.session_state:
            _passo_resposta(st.session_state[CHAVE_EMAIL])
        else:
            _passo_email()

        st.page_link(PAGINA_ENTRAR, label="Voltar para o login", icon=":material/arrow_back:")

    rodape()


def _passo_email() -> None:
    with st.form("form_recuperar_email"):
        email = st.text_input("E-mail da conta", key="recuperar_campo_email")
        enviar = st.form_submit_button("Continuar", type="primary", width="stretch")

    if not enviar:
        return

    if obter_pergunta(email) is None:
        st.error("Não encontramos uma conta com esse e-mail.", icon=":material/error:")
        return

    st.session_state[CHAVE_EMAIL] = email
    st.rerun()


def _passo_resposta(email: str) -> None:
    st.caption(f"Conta: {email.strip().lower()}")
    st.markdown(f"**{obter_pergunta(email)}**")

    with st.form("form_recuperar_resposta"):
        resposta = st.text_input("Resposta", key="recuperar_resposta")
        nova_senha = st.text_input(
            "Nova senha", type="password", key="recuperar_nova_senha", help="Mínimo de 6 caracteres."
        )
        confirmacao = st.text_input("Confirmar nova senha", type="password", key="recuperar_confirmacao")
        enviar = st.form_submit_button("Redefinir senha", type="primary", width="stretch")

    if st.button("Usar outro e-mail", key="recuperar_outro_email", type="tertiary"):
        st.session_state.pop(CHAVE_EMAIL, None)
        st.rerun()

    if not enviar:
        return

    if nova_senha != confirmacao:
        st.error("As senhas não conferem.", icon=":material/error:")
        return

    try:
        redefinir_senha(email, resposta, nova_senha)
    except ErroAutenticacao as erro:
        st.error(str(erro), icon=":material/error:")
        return

    st.session_state.pop(CHAVE_EMAIL, None)
    st.session_state[CHAVE_SUCESSO] = True
    st.rerun()
