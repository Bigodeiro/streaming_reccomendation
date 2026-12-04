import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados.conexao import inicializar_banco, obter_conexao
from servicos.autenticacao_servico import (
    EmailJaCadastradoError,
    ErroAutenticacao,
    RespostaSegurancaIncorretaError,
    autenticar,
    cadastrar,
    gerar_hash,
    normalizar_resposta,
    obter_pergunta,
    redefinir_senha,
    verificar_hash,
)


def _banco_de_teste(tmp_path: Path) -> Path:
    caminho = tmp_path / "auth.db"
    inicializar_banco(caminho)
    return caminho


def test_gerar_e_verificar_hash_com_sal():
    h1 = gerar_hash("minha_senha_123")
    h2 = gerar_hash("minha_senha_123")

    assert h1 != h2  # sais aleatórios produzem hashes diferentes
    assert "$" in h1
    assert "minha_senha_123" not in h1
    assert verificar_hash("minha_senha_123", h1)
    assert verificar_hash("minha_senha_123", h2)
    assert not verificar_hash("senha_errada", h1)
    assert not verificar_hash("minha_senha_123", "hash_invalido_sem_sal")


def test_cadastrar_salva_hashes_e_nunca_texto_plano(tmp_path):
    caminho = _banco_de_teste(tmp_path)

    usuario = cadastrar(
        nome="Ana Silva",
        email="  Ana@Exemplo.com ",
        senha="segredo123",
        pergunta_seguranca="Nome do primeiro pet?",
        resposta_seguranca="  Rex  ",
        caminho=caminho,
    )

    assert usuario.id is not None
    assert usuario.nome == "Ana Silva"
    assert usuario.email == "ana@exemplo.com"

    with obter_conexao(caminho) as conexao:
        linha = conexao.execute(
            "SELECT senha_hash, pergunta_seguranca, resposta_hash FROM usuarios WHERE id = ?",
            (usuario.id,),
        ).fetchone()

    assert linha["senha_hash"] != "segredo123"
    assert "segredo123" not in linha["senha_hash"]
    assert verificar_hash("segredo123", linha["senha_hash"])

    assert linha["pergunta_seguranca"] == "Nome do primeiro pet?"
    assert linha["resposta_hash"] != "Rex"
    assert "rex" not in linha["resposta_hash"].lower()
    assert verificar_hash(normalizar_resposta("REX"), linha["resposta_hash"])


def test_cadastrar_rejeita_email_duplicado(tmp_path):
    caminho = _banco_de_teste(tmp_path)

    cadastrar("Ana", "ana@exemplo.com", "senha123", "Pet?", "Rex", caminho=caminho)

    try:
        cadastrar("Outra Ana", "ANA@exemplo.com", "outra123", "Cor?", "Azul", caminho=caminho)
        assert False, "Deveria rejeitar e-mail duplicado"
    except EmailJaCadastradoError:
        pass


def test_cadastrar_valida_campos_obrigatorios(tmp_path):
    caminho = _banco_de_teste(tmp_path)

    casos_invalidos = [
        ("", "a@b.com", "123456", "Pet?", "Rex"),
        ("Ana", "email_invalido", "123456", "Pet?", "Rex"),
        ("Ana", "a@b.com", "123", "Pet?", "Rex"),
        ("Ana", "a@b.com", "123456", "   ", "Rex"),
        ("Ana", "a@b.com", "123456", "Pet?", "   "),
    ]

    for args in casos_invalidos:
        try:
            cadastrar(*args, caminho=caminho)
            assert False, f"Deveria falhar para {args}"
        except ErroAutenticacao:
            pass


def test_autenticar_com_sucesso_e_falhas(tmp_path):
    caminho = _banco_de_teste(tmp_path)

    criado = cadastrar(
        "Carlos", "carlos@exemplo.com", "minhasenha", "Cidade?", "Belo Horizonte", caminho=caminho
    )

    autenticado = autenticar("  CARLOS@exemplo.com ", "minhasenha", caminho=caminho)
    assert autenticado == criado

    assert autenticar("carlos@exemplo.com", "senha_errada", caminho=caminho) is None
    assert autenticar("naoexiste@exemplo.com", "minhasenha", caminho=caminho) is None
    assert autenticar("", "minhasenha", caminho=caminho) is None
    assert autenticar("carlos@exemplo.com", "", caminho=caminho) is None


def test_obter_pergunta_retorna_pergunta_ou_none(tmp_path):
    caminho = _banco_de_teste(tmp_path)

    cadastrar(
        "Maria",
        "maria@exemplo.com",
        "senha123",
        "Qual o nome da sua escola?",
        "Colegio Central",
        caminho=caminho,
    )

    assert obter_pergunta("  MARIA@exemplo.com ", caminho=caminho) == "Qual o nome da sua escola?"
    assert obter_pergunta("desconhecido@exemplo.com", caminho=caminho) is None
    assert obter_pergunta("   ", caminho=caminho) is None


def test_redefinir_senha_com_sucesso_ignora_maiusculas_e_espacos(tmp_path):
    caminho = _banco_de_teste(tmp_path)

    criado = cadastrar(
        "Lucas",
        "lucas@exemplo.com",
        "senha_antiga",
        "Nome do primeiro pet?",
        "  Bolinha   Azul ",
        caminho=caminho,
    )

    with obter_conexao(caminho) as conexao:
        hash_antigo = conexao.execute(
            "SELECT senha_hash FROM usuarios WHERE id = ?", (criado.id,)
        ).fetchone()["senha_hash"]

    redefinir_senha(
        email="  LUCAS@exemplo.com ",
        resposta="bolinha azul",
        nova_senha="nova_senha_456",
        caminho=caminho,
    )

    assert autenticar("lucas@exemplo.com", "senha_antiga", caminho=caminho) is None
    assert autenticar("lucas@exemplo.com", "nova_senha_456", caminho=caminho) == criado

    with obter_conexao(caminho) as conexao:
        hash_novo = conexao.execute(
            "SELECT senha_hash FROM usuarios WHERE id = ?", (criado.id,)
        ).fetchone()["senha_hash"]

    assert hash_novo != hash_antigo
    assert "nova_senha_456" not in hash_novo
    assert verificar_hash("nova_senha_456", hash_novo)


def test_redefinir_senha_rejeita_resposta_errada_ou_email_inexistente(tmp_path):
    caminho = _banco_de_teste(tmp_path)

    criado = cadastrar(
        "Julia", "julia@exemplo.com", "senha_original", "Cor favorita?", "Verde", caminho=caminho
    )

    for email, resposta in [
        ("julia@exemplo.com", "Azul"),
        ("outro@exemplo.com", "Verde"),
    ]:
        try:
            redefinir_senha(email, resposta, "outra_senha_123", caminho=caminho)
            assert False, f"Deveria rejeitar ({email}, {resposta})"
        except RespostaSegurancaIncorretaError:
            pass

    # Senha original deve permanecer válida
    assert autenticar("julia@exemplo.com", "senha_original", caminho=caminho) == criado


def test_redefinir_senha_valida_campos_e_tamanho_minimo(tmp_path):
    caminho = _banco_de_teste(tmp_path)

    cadastrar("Pedro", "pedro@exemplo.com", "senha123", "Cidade?", "Ouro Preto", caminho=caminho)

    casos_invalidos = [
        ("   ", "Ouro Preto", "nova_senha"),
        ("pedro@exemplo.com", "   ", "nova_senha"),
        ("pedro@exemplo.com", "Ouro Preto", "123"),
    ]

    for email, resposta, nova_senha in casos_invalidos:
        try:
            redefinir_senha(email, resposta, nova_senha, caminho=caminho)
            assert False, f"Deveria falhar para {(email, resposta, nova_senha)}"
        except ErroAutenticacao:
            pass
