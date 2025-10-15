"""Camada de armazenamento em SQLite para o gerenciador de senhas."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple


class Storage:
    """Abstrai operações de persistência (metadados e contas)."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(str(self.db_path))
        try:
            self.conn.execute("PRAGMA journal_mode=WAL;")
            self.conn.execute("PRAGMA foreign_keys=ON;")
        except Exception:
            pass
        self.initialize()

    def initialize(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS metadata(
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts(
                account TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                password_encrypted BLOB NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def is_initialized(self) -> bool:
        return (
            self.get_metadata("salt") is not None
            and self.get_metadata("verification") is not None
        )

    def set_metadata(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO metadata(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )
        self.conn.commit()

    def get_metadata(self, key: str) -> Optional[str]:
        cur = self.conn.execute("SELECT value FROM metadata WHERE key = ?", (key,))
        row = cur.fetchone()
        return row[0] if row else None

    def get_salt(self) -> Optional[bytes]:
        """Retorna o salt armazenado nos metadados como bytes."""
        salt_str = self.get_metadata("salt")
        if salt_str:
            try:
                import base64
                return base64.b64decode(salt_str)
            except Exception:
                return None
        return None

    def init_vault(self, salt: bytes) -> None:
        """Inicializa o cofre com o salt fornecido."""
        import base64
        salt_str = base64.b64encode(salt).decode('utf-8')
        self.set_metadata("salt", salt_str)
        self.set_metadata("verification", "initialized")

    def get_all_accounts(self) -> List[Tuple[str, str, bytes]]:
        """Retorna todas as contas com dados criptografados."""
        cur = self.conn.execute(
            "SELECT account, username, password_encrypted FROM accounts ORDER BY account"
        )
        return cur.fetchall()

    def remove_account(self, account: str) -> bool:
        """Remove uma conta (alias para delete_account)."""
        return self.delete_account(account)

    def add_account(self, account: str, username: str, password_encrypted: bytes) -> None:
        self.conn.execute(
            "INSERT INTO accounts(account, username, password_encrypted, updated_at) VALUES(?, ?, ?, ?)",
            (account, username, sqlite3.Binary(password_encrypted), datetime.utcnow().isoformat()),
        )
        self.conn.commit()

    def list_accounts(self) -> List[Tuple[str, str, str]]:
        cur = self.conn.execute(
            "SELECT account, username, updated_at FROM accounts ORDER BY account"
        )
        return cur.fetchall()

    def get_account(self, account: str) -> Optional[Tuple[str, str, bytes]]:
        cur = self.conn.execute(
            "SELECT account, username, password_encrypted FROM accounts WHERE account = ?",
            (account,),
        )
        row = cur.fetchone()
        return row if row else None

    def update_account(
        self, account: str, username: Optional[str], password_encrypted: Optional[bytes]
    ) -> None:
        set_clause = []
        params = []
        if username is not None:
            set_clause.append("username = ?")
            params.append(username)
        if password_encrypted is not None:
            set_clause.append("password_encrypted = ?")
            params.append(sqlite3.Binary(password_encrypted))
        if not set_clause:
            return
        set_clause.append("updated_at = ?")
        params.append(datetime.utcnow().isoformat())
        params.append(account)
        sql = "UPDATE accounts SET " + ", ".join(set_clause) + " WHERE account = ?"
        self.conn.execute(sql, tuple(params))
        self.conn.commit()

    def delete_account(self, account: str) -> bool:
        """
        Remove uma conta de forma segura e permanente.
        
        Args:
            account: Nome da conta a ser removida
            
        Returns:
            bool: True se a conta foi removida com sucesso, False se não foi encontrada
            
        Raises:
            Exception: Se ocorrer erro durante a operação de exclusão
        """
        try:
            # Verificar se a conta existe antes de tentar excluir
            check_cur = self.conn.execute("SELECT COUNT(*) FROM accounts WHERE account = ?", (account,))
            exists = check_cur.fetchone()[0] > 0
            
            if not exists:
                return False
            
            # Executar a exclusão com transação segura
            self.conn.execute("BEGIN TRANSACTION")
            
            try:
                # Remover a conta
                delete_cur = self.conn.execute("DELETE FROM accounts WHERE account = ?", (account,))
                rows_affected = delete_cur.rowcount
                
                # Verificar se a exclusão foi bem-sucedida
                if rows_affected > 0:
                    # Confirmar que a conta foi realmente removida
                    verify_cur = self.conn.execute("SELECT COUNT(*) FROM accounts WHERE account = ?", (account,))
                    still_exists = verify_cur.fetchone()[0] > 0
                    
                    if still_exists:
                        # Se ainda existe, algo deu errado - fazer rollback
                        self.conn.execute("ROLLBACK")
                        raise Exception("Falha na verificação pós-exclusão")
                    
                    # Commit da transação
                    self.conn.commit()
                    
                    # Executar VACUUM para limpar espaço no banco de dados
                    # (opcional, mas garante que os dados sejam realmente removidos)
                    try:
                        self.conn.execute("VACUUM")
                    except Exception:
                        # VACUUM pode falhar em algumas situações, mas não é crítico
                        pass
                    
                    return True
                else:
                    # Nenhuma linha foi afetada
                    self.conn.execute("ROLLBACK")
                    return False
                    
            except Exception as e:
                # Rollback em caso de erro
                self.conn.execute("ROLLBACK")
                raise Exception(f"Erro durante a exclusão: {str(e)}")
                
        except Exception as e:
            # Re-raise com contexto adicional
            raise Exception(f"Falha na operação de exclusão da conta '{account}': {str(e)}")

    def close(self) -> None:
        self.conn.close()