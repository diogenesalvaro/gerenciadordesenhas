"""Gerenciador de Senhas (CLI)"""

from __future__ import annotations

import argparse
import base64
import sys
from getpass import getpass
from pathlib import Path

from password_manager.crypto import CryptoManager, generate_secure_password
from password_manager.storage import Storage


DEFAULT_DB = "vault.db"


def init_cmd(args: argparse.Namespace) -> None:
    """Inicializa o cofre com senha-mestra e metadados criptográficos."""
    db_path = Path(args.db or DEFAULT_DB)
    storage = Storage(db_path)

    if storage.is_initialized():
        print("Cofre já inicializado. Se deseja reinicializar, remova o arquivo do banco.")
        storage.close()
        sys.exit(1)

    pwd1 = getpass("Defina a senha-mestra: ")
    pwd2 = getpass("Confirme a senha-mestra: ")
    if pwd1 != pwd2:
        print("As senhas não conferem.")
        storage.close()
        sys.exit(1)

    crypto = CryptoManager()
    salt = crypto.generate_salt()
    key = crypto.derive_key(pwd1, salt)
    verification_data = crypto.encrypt(key, b"vault_initialized")

    storage.init_vault(salt)
    storage.set_metadata("verification", base64.b64encode(verification_data).decode())

    print(f"Cofre inicializado em: {db_path.absolute()}")
    storage.close()


def unlock(storage: Storage, master_pwd: str) -> CryptoManager:
    """Desbloqueia o cofre e retorna o CryptoManager configurado."""
    if not storage.is_initialized():
        print("Cofre não inicializado. Execute 'init' primeiro.")
        storage.close()
        sys.exit(1)

    salt = storage.get_salt()
    if not salt:
        print("Erro: salt não encontrado.")
        storage.close()
        sys.exit(1)

    crypto = CryptoManager()
    key = crypto.derive_key(master_pwd, salt)

    verification_b64 = storage.get_metadata("verification")
    if verification_b64:
        try:
            verification_data = base64.b64decode(verification_b64)
            decrypted = crypto.decrypt(key, verification_data)
            if decrypted != b"vault_initialized":
                raise ValueError("Verificação falhou")
        except Exception:
            print("Senha-mestra incorreta.")
            storage.close()
            sys.exit(1)

    return crypto


def add_cmd(args: argparse.Namespace) -> None:
    """Adiciona uma nova conta ao cofre."""
    db_path = Path(args.db or DEFAULT_DB)
    storage = Storage(db_path)

    master_pwd = getpass("Senha-mestra: ")
    crypto = unlock(storage, master_pwd)
    key = crypto.derive_key(master_pwd, storage.get_salt())

    account = args.account
    username = args.username or input("Usuário: ")

    if args.generate:
        password = generate_secure_password(args.length or 16)
        print(f"Senha gerada: {password}")
    else:
        password = getpass("Senha da conta: ")

    password_encrypted = crypto.encrypt(key, password.encode())
    storage.add_account(account, username, password_encrypted)

    print(f"Conta '{account}' adicionada com sucesso.")
    storage.close()


def list_cmd(args: argparse.Namespace) -> None:
    """Lista todas as contas armazenadas."""
    db_path = Path(args.db or DEFAULT_DB)
    storage = Storage(db_path)

    master_pwd = getpass("Senha-mestra: ")
    unlock(storage, master_pwd)

    accounts = storage.list_accounts()
    if not accounts:
        print("Nenhuma conta encontrada.")
    else:
        print(f"{'Conta':<20} {'Usuário':<20} {'Atualizada em'}")
        print("-" * 60)
        for account, username, updated_at in accounts:
            print(f"{account:<20} {username:<20} {updated_at}")

    storage.close()


def get_cmd(args: argparse.Namespace) -> None:
    """Recupera e exibe os dados de uma conta específica."""
    db_path = Path(args.db or DEFAULT_DB)
    storage = Storage(db_path)

    master_pwd = getpass("Senha-mestra: ")
    crypto = unlock(storage, master_pwd)
    key = crypto.derive_key(master_pwd, storage.get_salt())

    account = args.account
    result = storage.get_account(account)
    if not result:
        print(f"Conta '{account}' não encontrada.")
        storage.close()
        sys.exit(1)

    _, username, password_encrypted = result
    password = crypto.decrypt(key, password_encrypted).decode()

    print(f"Conta: {account}")
    print(f"Usuário: {username}")
    print(f"Senha: {password}")

    storage.close()


def update_cmd(args: argparse.Namespace) -> None:
    """Atualiza uma conta existente."""
    db_path = Path(args.db or DEFAULT_DB)
    storage = Storage(db_path)

    master_pwd = getpass("Senha-mestra: ")
    crypto = unlock(storage, master_pwd)
    key = crypto.derive_key(master_pwd, storage.get_salt())

    account = args.account
    result = storage.get_account(account)
    if not result:
        print(f"Conta '{account}' não encontrada.")
        storage.close()
        sys.exit(1)

    new_username = args.username
    new_password_encrypted = None

    if args.generate:
        new_password = generate_secure_password(args.length or 16)
        print(f"Nova senha gerada: {new_password}")
        new_password_encrypted = crypto.encrypt(key, new_password.encode())
    elif args.password:
        new_password = getpass("Nova senha: ")
        new_password_encrypted = crypto.encrypt(key, new_password.encode())

    storage.update_account(account, new_username, new_password_encrypted)
    print(f"Conta '{account}' atualizada com sucesso.")
    storage.close()


def remove_cmd(args: argparse.Namespace) -> None:
    """Remove uma conta do cofre."""
    db_path = Path(args.db or DEFAULT_DB)
    storage = Storage(db_path)

    master_pwd = getpass("Senha-mestra: ")
    unlock(storage, master_pwd)

    account = args.account
    if storage.delete_account(account):
        print(f"Conta '{account}' removida com sucesso.")
    else:
        print(f"Conta '{account}' não encontrada.")

    storage.close()


def generate_cmd(args: argparse.Namespace) -> None:
    """Gera uma senha segura."""
    password = generate_secure_password(args.length or 16)
    print(f"Senha gerada: {password}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Gerenciador de Senhas")
    parser.add_argument("--db", help=f"Caminho do banco de dados (padrão: {DEFAULT_DB})")

    subparsers = parser.add_subparsers(dest="command", help="Comandos disponíveis")

    init_parser = subparsers.add_parser("init", help="Inicializa o cofre")
    init_parser.set_defaults(func=init_cmd)

    add_parser = subparsers.add_parser("add", help="Adiciona uma conta")
    add_parser.add_argument("--account", required=True, help="Nome da conta")
    add_parser.add_argument("--username", help="Nome de usuário")
    add_parser.add_argument("--generate", action="store_true", help="Gera senha automaticamente")
    add_parser.add_argument("--length", type=int, help="Comprimento da senha gerada")
    add_parser.set_defaults(func=add_cmd)

    list_parser = subparsers.add_parser("list", help="Lista todas as contas")
    list_parser.set_defaults(func=list_cmd)

    get_parser = subparsers.add_parser("get", help="Recupera dados de uma conta")
    get_parser.add_argument("--account", required=True, help="Nome da conta")
    get_parser.set_defaults(func=get_cmd)

    update_parser = subparsers.add_parser("update", help="Atualiza uma conta")
    update_parser.add_argument("--account", required=True, help="Nome da conta")
    update_parser.add_argument("--username", help="Novo nome de usuário")
    update_parser.add_argument("--password", action="store_true", help="Atualiza a senha")
    update_parser.add_argument("--generate", action="store_true", help="Gera nova senha")
    update_parser.add_argument("--length", type=int, help="Comprimento da nova senha")
    update_parser.set_defaults(func=update_cmd)

    remove_parser = subparsers.add_parser("remove", help="Remove uma conta")
    remove_parser.add_argument("--account", required=True, help="Nome da conta")
    remove_parser.set_defaults(func=remove_cmd)

    generate_parser = subparsers.add_parser("generate", help="Gera uma senha segura")
    generate_parser.add_argument("--length", type=int, help="Comprimento da senha")
    generate_parser.set_defaults(func=generate_cmd)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()