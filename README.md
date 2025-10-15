# Gerenciador de Senhas (CLI)

Um gerenciador de senhas simples e seguro em Python, com:
- Interface de linha de comando (CLI) intuitiva.
- Armazenamento local em SQLite.
- Criptografia robusta (PBKDF2 + Fernet, via `cryptography`).
- Senha-mestra para proteger o cofre.
- CRUD de contas e geração de senhas seguras.

## Requisitos

- Python 3.10+
- Dependências: `cryptography`

Instalação:

```
pip install -r requirements.txt
```

## Uso

Inicialize o cofre (define a senha-mestra e cria metadados):

```
python main.py init --db vault.db
```

Adicione uma conta:

```
python main.py add --account github --username seu_usuario
# Será solicitado a senha-mestra e a senha da conta (ou gere automaticamente com --generate)
```

Liste contas:

```
python main.py list
```

Obtenha senha de uma conta:

```
python main.py get --account github
```

Atualize uma conta:

```
python main.py update --account github --generate --length 20
# ou
python main.py update --account github --prompt
```

Remova uma conta:

```
python main.py remove --account github
```

Gere uma senha segura:

```
python main.py generate --length 24
```

## Segurança

- A senha-mestra nunca é armazenada; é usada para derivar a chave.
- O sal e um token criptografado são armazenados em `metadata` para validar a senha-mestra.
- As senhas das contas são criptografadas com Fernet antes de serem persistidas.

## Estrutura

```
├── main.py
└── password_manager/
    ├── __init__.py
    ├── crypto.py
    └── storage.py
```

## Observações

- Caso deseje reinicializar o cofre, remova o arquivo SQLite (`vault.db` por padrão).
- Não compartilhe nem versiona o banco de dados com terceiros.