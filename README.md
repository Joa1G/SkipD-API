# SkipD API

> Backend (REST API) do **SkipD** — um aplicativo de controle de faltas acadêmicas. Cadastre suas instituições e matérias, defina um limite de faltas e saiba exatamente quantas aulas você ainda pode "pular" sem ser reprovado por frequência.

A API gerencia **usuários**, **instituições de ensino** e **matérias**, controlando carga horária, faltas registradas e a grade de aulas por dia da semana. Toda a autenticação é feita via **JWT (Bearer Token)**.

---

## ✨ Funcionalidades

- 🔐 **Autenticação JWT** — cadastro, login e rotas protegidas com tokens de acesso (OAuth2 Password Flow).
- 👤 **Gestão de usuários** — CRUD completo, troca de senha, verificação de e‑mail disponível e status premium.
- 🏫 **Instituições** — cada usuário pode cadastrar várias instituições, cada uma com seu próprio limite de faltas.
- 📚 **Matérias** — cada instituição possui matérias com carga horária, faltas registradas, status e grade de aulas por dia da semana (domingo a sábado).
- 🔒 **Autorização por dono** — um usuário só acessa/edita os próprios dados (instituições e matérias).
- 📦 **Banco flexível** — SQLite em desenvolvimento e PostgreSQL em produção, sem mudança de código.
- 📄 **Documentação automática** — Swagger UI e ReDoc gerados pelo FastAPI.

---

## 🧱 Arquitetura

O projeto segue uma separação em camadas:

```
app/
├── main.py              # Ponto de entrada: cria o app FastAPI, CORS e registra os routers
├── api/                 # Camada de rotas (endpoints HTTP)
│   ├── routes.py        # Login (/token) e endpoint de teste
│   ├── usuario_routes.py
│   ├── instituicao_routes.py
│   └── materia_routes.py
├── services/            # Regras de negócio e acesso ao banco
│   ├── usuario_service.py
│   ├── instituicao_service.py
│   └── materia_service.py
├── models/              # Modelos ORM (SQLAlchemy) — tabelas do banco
│   ├── usuario.py
│   ├── instituicao.py
│   └── materia.py
├── schemas/             # Schemas Pydantic (validação de entrada/saída)
│   ├── usuario.py
│   ├── instituicao.py
│   └── materia.py
├── core/                # Infraestrutura
│   ├── auth.py          # Hash de senha (bcrypt) e geração/validação de JWT
│   └── database.py      # Engine assíncrona e detecção do banco
└── db/
    └── database.py      # Base declarativa e dependência get_db
```

**Fluxo de uma requisição:** `Rota (api/)` → valida com `Schema (schemas/)` → chama a `lógica (services/)` → persiste via `Modelo (models/)` no banco.

### Modelo de dados

```
Usuario (1) ──< (N) Instituicao (1) ──< (N) Materia
```

| Entidade | Campos principais |
|----------|-------------------|
| **Usuario** | `nome`, `email` (único), `senha` (hash), `is_premium`, `url_foto` |
| **Instituicao** | `nome`, `limite_faltas`, `usuario_id` |
| **Materia** | `nome`, `carga_horaria`, `faltas`, `status`, `aulas_domingo…aulas_sabado`, `instituicao_id` |

> A exclusão é em cascata: apagar um usuário remove suas instituições, e apagar uma instituição remove suas matérias.

---

## 🛠️ Tecnologias

- **[FastAPI](https://fastapi.tiangolo.com/)** — framework web assíncrono
- **[SQLAlchemy 2.0](https://www.sqlalchemy.org/)** (async) — ORM
- **[Pydantic v2](https://docs.pydantic.dev/)** — validação de dados
- **[Uvicorn](https://www.uvicorn.org/)** — servidor ASGI
- **JWT** (`python-jose`) + **bcrypt** (`passlib`) — autenticação e hash de senha
- **SQLite** (dev) / **PostgreSQL** (prod) — banco de dados (`aiosqlite` / `asyncpg`)
- **Python 3.11**

---

## 🚀 Como rodar localmente

### 1. Pré-requisitos
- Python 3.11+

### 2. Clonar e instalar dependências

```bash
git clone https://github.com/Joa1G/SkipD-API.git
cd SkipD-API

# criar e ativar ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows

# instalar dependências
pip install -r requirements.txt
```

### 3. Configurar variáveis de ambiente

Copie o arquivo de exemplo e ajuste conforme necessário:

```bash
cp .env.example .env
```

```env
# Banco local (SQLite) — padrão para desenvolvimento
DATABASE_URL=sqlite+aiosqlite:///./skipddb.db

# Chave usada para assinar os tokens JWT
SECRET_KEY=sua-chave-secreta-aqui
```

> Se `DATABASE_URL` não for definida, a API usa SQLite automaticamente. As tabelas são criadas sozinhas na inicialização.

### 4. Iniciar o servidor

```bash
uvicorn app.main:app --reload
```

A API ficará disponível em **http://localhost:8000**.

### 5. Acessar a documentação

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## 📡 Endpoints

Todos os endpoints possuem o prefixo `/api`.

### Autenticação
| Método | Rota | Descrição | Autenticado |
|--------|------|-----------|:-----------:|
| `POST` | `/api/token` | Login (recebe `username`=email e `password`); retorna o token JWT e os dados do usuário | ❌ |
| `GET`  | `/api/secure-endpoint` | Endpoint de teste protegido | ✅ |

### Usuários — `/api/user`
| Método | Rota | Descrição | Autenticado |
|--------|------|-----------|:-----------:|
| `POST` | `/api/user` | Cria um novo usuário | ❌ |
| `GET`  | `/api/user` | Lista todos os usuários | ❌ |
| `GET`  | `/api/user/{user_id}` | Busca um usuário pelo ID | ✅ |
| `PUT`  | `/api/user/{user_id}` | Atualiza um usuário | ✅ |
| `DELETE` | `/api/user/{user_id}` | Remove um usuário | ✅ |
| `PUT`  | `/api/user/{user_id}/change-password` | Altera a senha | ✅ |
| `PUT`  | `/api/user/{user_id}/premium` | Alterna o status premium | ✅ |
| `POST` | `/api/user/check-email` | Verifica se um e-mail já está em uso | ❌ |
| `POST` | `/api/user/verify-password` | Confere se a senha informada está correta | ✅ |

### Instituições — `/api/instituition`
| Método | Rota | Descrição | Autenticado |
|--------|------|-----------|:-----------:|
| `POST` | `/api/instituition/{user_id}` | Cria uma instituição para o usuário | ❌ |
| `GET`  | `/api/instituition/all/{user_id}` | Lista as instituições do usuário | ✅ |
| `GET`  | `/api/instituition/{instituicao_id}` | Busca uma instituição pelo ID | ✅ |
| `PUT`  | `/api/instituition/{instituicao_id}` | Atualiza uma instituição | ✅ |
| `DELETE` | `/api/instituition/{instituicao_id}` | Remove uma instituição | ✅ |

### Matérias — `/api/subject`
| Método | Rota | Descrição | Autenticado |
|--------|------|-----------|:-----------:|
| `POST` | `/api/subject/{instituition_id}` | Cria uma matéria na instituição | ✅ |
| `GET`  | `/api/subject/all/{instituition_id}` | Lista as matérias da instituição | ✅ |
| `GET`  | `/api/subject/{materia_id}` | Busca uma matéria pelo ID | ✅ |
| `PUT`  | `/api/subject/{materia_id}` | Atualiza uma matéria | ✅ |
| `DELETE` | `/api/subject/{materia_id}` | Remove uma matéria | ✅ |

---

## 🔑 Exemplo de uso

**1. Criar usuário**
```bash
curl -X POST http://localhost:8000/api/user \
  -H "Content-Type: application/json" \
  -d '{"nome": "João", "email": "joao@email.com", "senha": "123456"}'
```

**2. Fazer login e obter o token**
```bash
curl -X POST http://localhost:8000/api/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=joao@email.com&password=123456"
```
Resposta:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiI...",
  "token_type": "bearer",
  "usuario": { "id": 1, "nome": "João", "email": "joao@email.com", "is_premium": false, "url_foto": "" }
}
```

**3. Acessar uma rota protegida**
```bash
curl http://localhost:8000/api/instituition/all/1 \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

> O token expira em **60 minutos**.

---

## ☁️ Deploy

O projeto está pronto para deploy em **[Render](https://render.com/)** (arquivo `render.yaml`) e em qualquer plataforma compatível com `Procfile` (ex.: Railway, Heroku).

Em produção, basta definir a variável `DATABASE_URL` apontando para um PostgreSQL — a aplicação converte automaticamente os formatos `postgres://` e `postgresql://` para o driver assíncrono `postgresql+asyncpg://`.

Comando de start usado em produção:
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

---

## 📁 Variáveis de ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `DATABASE_URL` | URL de conexão com o banco | `sqlite+aiosqlite:///./skipddb.db` |
| `SECRET_KEY` | Chave para assinar os tokens JWT | `fallback-secret-key-for-development` |

> ⚠️ Em produção, **sempre** defina uma `SECRET_KEY` forte e exclusiva.
