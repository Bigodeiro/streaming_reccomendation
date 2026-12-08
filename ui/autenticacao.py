"""Telas de cadastro e login, com controle de sessão (H1.2).

A sessão fica em st.session_state["usuario_id"] como a tupla (id, nome), o mesmo
formato que as outras telas já usam. Quem não tem essa chave só enxerga a página
de entrada (ver ui/navegacao.py).
"""

import streamlit as st

from models.usuario import Usuario
from servicos.autenticacao_servico import ErroAutenticacao, autenticar, cadastrar
from ui.identidade import cabecalho, rodape, titulo_pagina

CHAVE_SESSAO = "usuario_id"

PERGUNTAS_SEGURANCA = [
    "Qual o nome do seu primeiro animal de estimação?",
    "Em que cidade você nasceu?",
    "Qual o nome da sua primeira escola?",
    "Qual era o seu apelido de infância?",
    "Qual o nome da rua onde você cresceu?",
]

# Estados de telas que pertencem a quem estava logado antes.
_CHAVES_POR_USUARIO = ("termo_busca", "recomendacao")


def usuario_logado() -> bool:
    return CHAVE_SESSAO in st.session_state


def iniciar_sessao(usuario: Usuario) -> None:
    """Guarda o usuário na sessão e limpa o que sobrou de uma sessão anterior."""
    encerrar_sessao()
    st.session_state[CHAVE_SESSAO] = (usuario.id, usuario.nome)


def encerrar_sessao() -> None:
    st.session_state.pop(CHAVE_SESSAO, None)
    for chave in _CHAVES_POR_USUARIO:
        st.session_state.pop(chave, None)


def renderizar_entrada() -> None:
    """Página única para quem ainda não entrou: abas Entrar e Criar conta."""
    cabecalho()

    _, centro, _ = st.columns([1, 2, 1])
    with centro:
        aba_entrar, aba_cadastro = st.tabs(["Entrar", "Criar conta"])
        with aba_entrar:
            _formulario_login()
        with aba_cadastro:
            _formulario_cadastro()

    rodape()


def _formulario_login() -> None:
    with st.form("form_login"):
        email = st.text_input("E-mail", key="login_email")
        senha = st.text_input("Senha", type="password", key="login_senha")
        enviar = st.form_submit_button(
            "Entrar", type="primary", icon=":material/login:", width="stretch"
        )

    if enviar:
        usuario = autenticar(email, senha)
        if usuario is None:
            # Mesma mensagem para e-mail inexistente e senha errada.
            st.error("E-mail ou senha incorretos.", icon=":material/error:")
        else:
            iniciar_sessao(usuario)
            st.rerun()

    from ui.navegacao import PAGINA_RECUPERAR_SENHA  # import tardio: navegacao importa as telas

    st.page_link(PAGINA_RECUPERAR_SENHA, label="Esqueci minha senha", icon=":material/lock_reset:")


def _formulario_cadastro() -> None:
    with st.form("form_cadastro"):
        nome = st.text_input("Nome", key="cadastro_nome")
        email = st.text_input("E-mail", key="cadastro_email")
        senha = st.text_input(
            "Senha", type="password", key="cadastro_senha", help="Mínimo de 6 caracteres."
        )
        confirmacao = st.text_input(
            "Confirmar senha", type="password", key="cadastro_confirmacao"
        )
        pergunta = st.selectbox(
            "Pergunta de segurança",
            PERGUNTAS_SEGURANCA,
            key="cadastro_pergunta",
            help="Usada para recuperar a senha caso você a esqueça.",
        )
        resposta = st.text_input("Resposta", key="cadastro_resposta")
        enviar = st.form_submit_button(
            "Criar conta", type="primary", icon=":material/person_add:", width="stretch"
        )

    if not enviar:
        return

    if senha != confirmacao:
        st.error("As senhas não conferem.", icon=":material/error:")
        return

    try:
        usuario = cadastrar(nome, email, senha, pergunta, resposta)
    except ErroAutenticacao as erro:
        st.error(str(erro), icon=":material/error:")
        return

    iniciar_sessao(usuario)
    st.rerun()


def renderizar_conta() -> None:
    """Página 'Conta': mostra quem está logado e permite sair."""
    cabecalho(compacto=True)
    titulo_pagina("Conta", "Você está conectado.")

    nome = st.session_state[CHAVE_SESSAO][1]
    with st.container(border=True):
        st.markdown(f"**{nome}**")
        if st.button("Sair", key="conta_sair", icon=":material/logout:"):
            encerrar_sessao()
            st.rerun()

    rodape()
