"""Ponto de entrada do sistema. Para rodar: streamlit run app.py
"""
import streamlit as st

from dados.conexao import inicializar_banco
from dados.carga_inicial import garantir_streamings_e_planos, garantir_usuario_demo
from ui.identidade import CAMINHO_LOGO, NOME_APP, aplicar_estilo
from ui.autenticacao import usuario_logado
from ui.navegacao import PAGINAS, PAGINAS_DESLOGADO

st.set_page_config(page_title=NOME_APP, page_icon=":material/travel_explore:")

inicializar_banco()
garantir_streamings_e_planos()
garantir_usuario_demo()  # só migra bancos antigos; o login real é em ui/autenticacao.py

aplicar_estilo()
st.logo(str(CAMINHO_LOGO), size="large")

st.navigation(PAGINAS if usuario_logado() else PAGINAS_DESLOGADO, position="top").run()