"""Serviço de autenticação de usuários (Sprint 3 — H1.1 e H1.3).

Responsável por:
- Geração e verificação de hash com sal (PBKDF2-HMAC-SHA256 via hashlib).
- Normalização de e-mail e resposta de segurança.
- Cadastro de novos usuários com validação de e-mail único (H1.1).
- Autenticação (login) por e-mail e senha (H1.1).
- Recuperação de senha por pergunta de segurança (H1.3).
"""

import hashlib
import hmac
import secrets
import sqlite3
from pathlib import Path

from dados.conexao import CAMINHO_BANCO, obter_conexao
from models.usuario import Usuario

_ALGORITMO_HASH = "sha256"
_ITERACOES_PBKDF2 = 200_000
_TAMANHO_SAL_BYTES = 16
_TAMANHO_MINIMO_SENHA = 6


class ErroAutenticacao(ValueError):
    """Erro de validação ou regra de negócio na autenticação."""


class EmailJaCadastradoError(ErroAutenticacao):
    """Levantado quando já existe um usuário com o mesmo e-mail."""


class RespostaSegurancaIncorretaError(ErroAutenticacao):
    """Levantado quando o e-mail não existe ou a resposta de segurança não confere."""


def normalizar_email(email: str) -> str:
    """Remove espaços nas pontas e converte o e-mail para minúsculas."""
    return email.strip().lower()


def normalizar_resposta(resposta: str) -> str:
    """Normaliza resposta de segurança ignorando maiúsculas e espaços extras."""
    return " ".join(resposta.strip().casefold().split())


def gerar_hash(texto: str, sal: str | None = None) -> str:
    """Gera um hash com sal no formato '<sal_hex>$<hash_hex>' usando PBKDF2."""
    sal_usado = sal if sal is not None else secrets.token_hex(_TAMANHO_SAL_BYTES)
    derivado = hashlib.pbkdf2_hmac(
        _ALGORITMO_HASH,
        texto.encode("utf-8"),
        bytes.fromhex(sal_usado),
        _ITERACOES_PBKDF2,
    )
    return f"{sal_usado}${derivado.hex()}"


def verificar_hash(texto: str, hash_armazenado: str) -> bool:
    """Compara um texto plano com um hash no formato '<sal_hex>$<hash_hex>'."""
    if "$" not in hash_armazenado:
        return False
    sal_hex, hash_esperado = hash_armazenado.split("$", 1)
    try:
        hash_calculado = gerar_hash(texto, sal=sal_hex).split("$", 1)[1]
    except ValueError:
        return False
    return hmac.compare_digest(hash_calculado, hash_esperado)


def _validar_email(email: str) -> None:
    if not email or "@" not in email:
        raise ErroAutenticacao("Informe um e-mail válido.")
    local, _, dominio = email.partition("@")
    if not local or "." not in dominio or dominio.startswith(".") or dominio.endswith("."):
        raise ErroAutenticacao("Informe um e-mail válido.")


def cadastrar(
    nome: str,
    email: str,
    senha: str,
    pergunta_seguranca: str,
    resposta_seguranca: str,
    caminho: Path = CAMINHO_BANCO,
) -> Usuario:
    """Cadastra um novo usuário com senha e resposta de segurança em hash com sal."""
    nome_limpo = nome.strip()
    email_norm = normalizar_email(email)
    pergunta_limpa = pergunta_seguranca.strip()
    resposta_norm = normalizar_resposta(resposta_seguranca)

    if not nome_limpo:
        raise ErroAutenticacao("Informe o nome do usuário.")
    _validar_email(email_norm)
    if len(senha) < _TAMANHO_MINIMO_SENHA:
        raise ErroAutenticacao(
            f"A senha deve ter pelo menos {_TAMANHO_MINIMO_SENHA} caracteres."
        )
    if not pergunta_limpa:
        raise ErroAutenticacao("Informe uma pergunta de segurança.")
    if not resposta_norm:
        raise ErroAutenticacao("Informe a resposta da pergunta de segurança.")

    senha_hash = gerar_hash(senha)
    resposta_hash = gerar_hash(resposta_norm)

    with obter_conexao(caminho) as conexao:
        existente = conexao.execute(
            "SELECT 1 FROM usuarios WHERE email = ?", (email_norm,)
        ).fetchone()
        if existente is not None:
            raise EmailJaCadastradoError("Este e-mail já está cadastrado.")

        try:
            cursor = conexao.execute(
                """
                INSERT INTO usuarios
                    (nome, email, senha_hash, pergunta_seguranca, resposta_hash)
                VALUES (?, ?, ?, ?, ?)
                """,
                (nome_limpo, email_norm, senha_hash, pergunta_limpa, resposta_hash),
            )
        except sqlite3.IntegrityError as erro:
            raise EmailJaCadastradoError("Este e-mail já está cadastrado.") from erro

        usuario_id = cursor.lastrowid

    return Usuario(id=usuario_id, nome=nome_limpo, email=email_norm)


def autenticar(
    email: str, senha: str, caminho: Path = CAMINHO_BANCO
) -> Usuario | None:
    """Autentica um usuário por e-mail e senha. Retorna Usuario ou None."""
    email_norm = normalizar_email(email)
    if not email_norm or not senha:
        return None

    with obter_conexao(caminho) as conexao:
        linha = conexao.execute(
            "SELECT id, nome, email, senha_hash FROM usuarios WHERE email = ?",
            (email_norm,),
        ).fetchone()

    if linha is None:
        return None

    if not verificar_hash(senha, linha["senha_hash"]):
        return None

    return Usuario(id=linha["id"], nome=linha["nome"], email=linha["email"])


def obter_pergunta(email: str, caminho: Path = CAMINHO_BANCO) -> str | None:
    """Devolve a pergunta de segurança cadastrada para o e-mail, ou None (H1.3)."""
    email_norm = normalizar_email(email)
    if not email_norm:
        return None

    with obter_conexao(caminho) as conexao:
        linha = conexao.execute(
            "SELECT pergunta_seguranca FROM usuarios WHERE email = ?",
            (email_norm,),
        ).fetchone()

    return linha["pergunta_seguranca"] if linha is not None else None


def redefinir_senha(
    email: str,
    resposta: str,
    nova_senha: str,
    caminho: Path = CAMINHO_BANCO,
) -> None:
    """Redefine a senha do usuário validando a resposta de segurança por hash (H1.3)."""
    email_norm = normalizar_email(email)
    resposta_norm = normalizar_resposta(resposta)

    if not email_norm:
        raise ErroAutenticacao("Informe o e-mail cadastrado.")
    if not resposta_norm:
        raise ErroAutenticacao("Informe a resposta da pergunta de segurança.")
    if len(nova_senha) < _TAMANHO_MINIMO_SENHA:
        raise ErroAutenticacao(
            f"A nova senha deve ter pelo menos {_TAMANHO_MINIMO_SENHA} caracteres."
        )

    with obter_conexao(caminho) as conexao:
        linha = conexao.execute(
            "SELECT id, resposta_hash FROM usuarios WHERE email = ?",
            (email_norm,),
        ).fetchone()

        if linha is None or not verificar_hash(resposta_norm, linha["resposta_hash"]):
            raise RespostaSegurancaIncorretaError(
                "E-mail ou resposta de segurança inválidos."
            )

        novo_hash = gerar_hash(nova_senha)
        conexao.execute(
            "UPDATE usuarios SET senha_hash = ? WHERE id = ?",
            (novo_hash, linha["id"]),
        )
