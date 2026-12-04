"""Testes da tela de entrada e da sessão (H1.2)."""

import sys
import uuid
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados.conexao import inicializar_banco, obter_conexao
from servicos.autenticacao_servico import cadastrar

CAMINHO_APP = str(Path(__file__).resolve().parent.parent / "app.py")
SENHA = "senha123"


@pytest.fixture
def email():
    """E-mail único por teste; o usuário criado é apagado no fim."""
    inicializar_banco()
    valor = f"teste-{uuid.uuid4().hex[:8]}@exemplo.com"
    yield valor
    with obter_conexao() as conexao:
        conexao.execute("DELETE FROM usuarios WHERE email = ?", (valor,))


def _abrir() -> AppTest:
    app = AppTest.from_file(CAMINHO_APP, default_timeout=20)
    app.run()
    assert not app.exception
    return app


def _botao(app: AppTest, rotulo: str):
    return next(b for b in app.button if b.label == rotulo)


def _logar(app: AppTest, email: str, senha: str) -> None:
    app.text_input(key="login_email").input(email)
    app.text_input(key="login_senha").input(senha)
    _botao(app, "Entrar").click().run()


def test_sem_sessao_mostra_so_a_entrada():
    app = _abrir()
    assert "usuario_id" not in app.session_state
    assert app.text_input(key="login_email")
    assert not [b for b in app.button if b.key == "busca_favoritar_2"]


def test_login_correto_inicia_sessao_e_abre_o_app(email):
    cadastrar("Maria", email, SENHA, "Pergunta?", "resposta")
    app = _abrir()
    _logar(app, email, SENHA)

    assert not app.exception
    assert app.session_state["usuario_id"][1] == "Maria"
    assert app.text_input(key="termo_busca")  # home de busca


def test_login_com_senha_errada_mostra_erro_e_nao_entra(email):
    cadastrar("Maria", email, SENHA, "Pergunta?", "resposta")
    app = _abrir()
    _logar(app, email, "outra-senha")

    assert "usuario_id" not in app.session_state
    assert [e.value for e in app.error] == ["E-mail ou senha incorretos."]


def test_cadastro_cria_conta_e_ja_entra(email):
    app = _abrir()
    app.text_input(key="cadastro_nome").input("Joana")
    app.text_input(key="cadastro_email").input(email)
    app.text_input(key="cadastro_senha").input(SENHA)
    app.text_input(key="cadastro_confirmacao").input(SENHA)
    app.text_input(key="cadastro_resposta").input("Rex")
    _botao(app, "Criar conta").click().run()

    assert not app.exception
    assert app.session_state["usuario_id"][1] == "Joana"


def test_cadastro_com_senhas_diferentes_nao_cria_conta(email):
    app = _abrir()
    app.text_input(key="cadastro_nome").input("Joana")
    app.text_input(key="cadastro_email").input(email)
    app.text_input(key="cadastro_senha").input(SENHA)
    app.text_input(key="cadastro_confirmacao").input("diferente")
    app.text_input(key="cadastro_resposta").input("Rex")
    _botao(app, "Criar conta").click().run()

    assert "usuario_id" not in app.session_state
    assert [e.value for e in app.error] == ["As senhas não conferem."]


def test_cadastro_com_email_repetido_mostra_erro(email):
    cadastrar("Maria", email, SENHA, "Pergunta?", "resposta")
    app = _abrir()
    app.text_input(key="cadastro_nome").input("Outra")
    app.text_input(key="cadastro_email").input(email)
    app.text_input(key="cadastro_senha").input(SENHA)
    app.text_input(key="cadastro_confirmacao").input(SENHA)
    app.text_input(key="cadastro_resposta").input("Rex")
    _botao(app, "Criar conta").click().run()

    assert "usuario_id" not in app.session_state
    assert [e.value for e in app.error] == ["Este e-mail já está cadastrado."]


def test_sair_encerra_a_sessao_e_limpa_o_estado_do_usuario():
    def tela():
        import streamlit as st

        from ui import autenticacao

        st.session_state["usuario_id"] = (1, "Maria")
        st.session_state["termo_busca"] = "matrix"
        autenticacao.encerrar_sessao()
        st.write(sorted(st.session_state.keys()))

    app = AppTest.from_function(tela, default_timeout=15)
    app.run()
    assert not app.exception
    assert "usuario_id" not in app.session_state
    assert "termo_busca" not in app.session_state


def test_botao_sair_da_pagina_conta_encerra_a_sessao():
    def tela():
        import sys
        from pathlib import Path

        sys.path.insert(0, str(Path.cwd()))
        from ui import autenticacao

        autenticacao.renderizar_conta()

    app = AppTest.from_function(tela, default_timeout=15)
    app.session_state["usuario_id"] = (1, "Maria")
    app.run()
    assert not app.exception
    _botao(app, "Sair").click().run()
    assert "usuario_id" not in app.session_state


# ---- Recuperar senha (H1.3, tela) ----

def _tela_recuperar():
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path.cwd()))
    from ui import recuperar_senha

    recuperar_senha.renderizar()


def _abrir_recuperar() -> AppTest:
    app = AppTest.from_function(_tela_recuperar, default_timeout=20)
    app.run()
    assert not app.exception
    return app


def test_recuperar_com_email_inexistente_mostra_erro():
    inicializar_banco()
    app = _abrir_recuperar()
    app.text_input(key="recuperar_campo_email").input("ninguem@exemplo.com")
    _botao(app, "Continuar").click().run()

    assert [e.value for e in app.error] == ["Não encontramos uma conta com esse e-mail."]


def test_recuperar_senha_fluxo_completo(email):
    cadastrar("Maria", email, SENHA, "Qual o nome do seu cachorro?", "Rex")
    app = _abrir_recuperar()
    app.text_input(key="recuperar_campo_email").input(email)
    _botao(app, "Continuar").click().run()

    assert "Qual o nome do seu cachorro?" in " ".join(m.value for m in app.markdown)

    app.text_input(key="recuperar_resposta").input("  rex ")
    app.text_input(key="recuperar_nova_senha").input("nova-senha-1")
    app.text_input(key="recuperar_confirmacao").input("nova-senha-1")
    _botao(app, "Redefinir senha").click().run()

    assert not app.exception
    assert [s.value for s in app.success] == ["Senha redefinida. Agora você já pode entrar."]

    from servicos.autenticacao_servico import autenticar

    assert autenticar(email, "nova-senha-1") is not None
    assert autenticar(email, SENHA) is None


def test_recuperar_com_resposta_errada_nao_troca_a_senha(email):
    cadastrar("Maria", email, SENHA, "Pergunta?", "Rex")
    app = _abrir_recuperar()
    app.text_input(key="recuperar_campo_email").input(email)
    _botao(app, "Continuar").click().run()
    app.text_input(key="recuperar_resposta").input("outra")
    app.text_input(key="recuperar_nova_senha").input("nova-senha-1")
    app.text_input(key="recuperar_confirmacao").input("nova-senha-1")
    _botao(app, "Redefinir senha").click().run()

    assert [e.value for e in app.error] == ["E-mail ou resposta de segurança inválidos."]

    from servicos.autenticacao_servico import autenticar

    assert autenticar(email, SENHA) is not None


def test_login_tem_link_esqueci_minha_senha():
    app = _abrir()
    rotulos = [str(el.proto.label) for el in app.get("page_link")]
    assert "Esqueci minha senha" in rotulos
