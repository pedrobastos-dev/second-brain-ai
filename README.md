# Second Brain AI

> Segundo Cérebro de IA sobre PDFs de estudo, construído em camadas com Python, PostgreSQL e `pgvector` (Neon). Evolução planejada rumo a RAG com citações, Evals, memória persistente, MCP e integração de e-mail com aprovação humana.

**Status atual:** 🚧 Em desenvolvimento - **Etapa 1.1 concluída** (fundação de ambiente, segurança e validação do banco vetorial na nuvem).

---

## Por que este projeto existe

O objetivo é construir uma ferramenta útil no dia a dia e aprender Engenharia de IA na prática - sem juntar tudo de uma vez na primeira versão. Cada tecnologia só entra quando resolve uma necessidade real da etapa anterior:

- **Fase 1 (atual):** núcleo sobre PDFs acadêmicos (ingestão, tokens, *chunking*, embeddings, RAG, Evals, memória e servidor MCP).
- **Fase 2 (planejada):** segundo servidor MCP para triagem e rascunhos de e-mail (*human-in-the-loop*, sem envio automático e com cuidados contra *prompt injection* indireto).

### Por que PostgreSQL + `pgvector` no Neon?

Em vez de iniciar com uma base vetorial local em arquivo no Python, a fundação já usa banco relacional com suporte vetorial na nuvem:

- Permite combinar tabelas relacionais, filtros SQL, memória e busca vetorial no mesmo lugar.
- Contorna limitações locais de instalação da extensão `vector` no Windows.
- Mantém uma arquitetura mais próxima de cenários reais de produção, usando um banco isolado deste repositório.

---

## Roadmap

| Etapa | Escopo | Conceitos exercitados | Status |
| :--- | :--- | :--- | :--- |
| **1.1** | Repositório base, `.venv`, `.env` e validação do `pgvector` no Neon | Isolamento de ambiente, credenciais e banco vetorial em nuvem | ✅ Concluída |
| **1.2** | Leitura de PDF, limpeza de texto, contagem de tokens e *chunking* | **Tokens**, janela de contexto e ingestão | ⏳ Próxima |
| **1.3** | Embeddings (`paraphrase-multilingual-MiniLM-L12-v2`, 384d), índice HNSW e busca/resposta com citação | **Transformer** (*encoder* vs. *decoder*), **Embeddings** e **RAG** | 🗓️ Planejada |
| **1.4** | *Golden dataset* (20–30 perguntas reais) + script de avaliação | **Evals** determinísticos e *LLM-as-a-judge* | 🗓️ Planejada |
| **1.5** | Histórico de revisões/erros no banco, *Tools/Skills* e servidor MCP | **Memória** (curta vs. longa), **Skills/Tools** e **MCP** | 🗓️ Planejada |
| **2.0** | Segundo servidor MCP para e-mail (triagem e rascunho) | *Human-in-the-loop* e defesa contra *prompt injection* indireto | 🗓️ Planejada |

---

## O que já funciona (Etapa 1.1)

O script `src/db/test_connection.py` já foi executado e validado com sucesso no ambiente local (**Windows 11 + VS Code + Git Bash**) conectado ao Neon:

- Conexão autenticada Python ↔ **PostgreSQL 18.7** via **`psycopg` v3** (`psycopg[binary]`) com `connect_timeout=15`.
- Leitura de credenciais via `python-dotenv` a partir de `.env` (UTF-8), mantendo a `DATABASE_URL` fora do código e do Git.
- Ativação idempotente da extensão vetorial (`CREATE EXTENSION IF NOT EXISTS vector;`) e checagem no catálogo `pg_extension` com consulta parametrizada (`%s`), confirmando **`pgvector v0.8.7`**.
- Teste do operador de distância cosseno (`<=>`) diretamente no PostgreSQL:
  - Vetores idênticos (`[1, 0, 0]` vs. `[1, 0, 0]`): **`0.00`**
  - Vetores ortogonais (`[1, 0, 0]` vs. `[0, 1, 0]`): **`1.00`**

---

## Estrutura do repositório

Apenas os arquivos da Etapa 1.1 estão versionados hoje. As demais pastas entram conforme cada etapa for implementada (o Git não rastreia diretórios vazios):

```text
second-brain-ai/
├── data/
│   └── raw/                  # PDFs locais de estudo (FORA do Git)
├── src/
│   ├── db/
│   │   └── test_connection.py  # Validação de conexão, pgvector e distância cosseno
│   ├── ingestion/            # (Planejado - Etapa 1.2) Parsing de PDF, tokens e chunking
│   ├── rag/                  # (Planejado - Etapa 1.3) Embeddings, busca e geração
│   └── mcp/                  # (Planejado - Etapas 1.5 / 2.0) Servidores MCP
├── docs/                     # (Planejado) Diagramas e evidências
├── evals/                    # (Planejado - Etapa 1.4) Golden dataset e resultados
├── .env.example              # Modelo público de variáveis de ambiente
├── .gitignore                # Bloqueia .env, .venv/, cache e PDFs locais
├── requirements.txt          # Dependências atuais
└── README.md
```

---

## Stack atual (Etapa 1.1)

- **Linguagem:** Python 3.10+
- **Driver PostgreSQL:** `psycopg[binary]` (v3 - escolhido no lugar do `psycopg2-binary` por lidar melhor com encoding no Windows)
- **Configuração:** `python-dotenv`
- **Banco vetorial em nuvem:** PostgreSQL 18.7 (Neon) + `pgvector v0.8.7`

---

## Como executar localmente

Os comandos abaixo foram testados no **Git Bash** (Windows 11).

### 1. Clonar e criar o ambiente virtual

> **Dica no Windows:** prefira clonar fora de pastas sincronizadas pelo OneDrive (como `Documentos` ou `Área de Trabalho`), por exemplo em `C:\Dev\`, para evitar travamentos em `.venv` e `.git`.

```bash
git clone [https://github.com/pedrobastos-dev/second-brain-ai.git](https://github.com/pedrobastos-dev/second-brain-ai.git)
cd second-brain-ai
python -m venv .venv
source .venv/Scripts/activate
```

*(No PowerShell, a ativação é `.venv\Scripts\Activate.ps1`. Se `python` não abrir o Python 3, teste `py -3`.)*

### 2. Instalar dependências

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

> **Por que `python -m pip`?** No Windows com Git Bash, chamar `pip` sozinho pode apontar para outro Python fora do `.venv` e gerar `ModuleNotFoundError: No module named 'psycopg'`.

### 3. Configurar variáveis de ambiente

Crie um projeto novo no [Neon](https://neon.tech/), copie a string de conexão PostgreSQL e gere um arquivo `.env` na raiz do projeto (salvo em **UTF-8**, usando `.env.example` como base):

```env
DATABASE_URL=postgresql://USUARIO:SENHA@HOST_DO_NEON/NOME_DO_BANCO?sslmode=require
```

### 4. Validar conexão e `pgvector`

```bash
python src/db/test_connection.py
```

Saída esperada:

```text
Conexão OK | Banco: <nome_do_banco> | Usuário: <usuario>
Servidor: PostgreSQL 18.7
pgvector OK | vector v0.8.7
Distância cosseno OK | idênticos=0.00 | ortogonais=1.00
```

> **Possível lentidão na 1ª execução:** bancos gratuitos no Neon entram em suspensão quando ociosos (*cold start*) e podem levar alguns segundos para responder.

---

## Segurança e boas práticas

- `.env`, `.venv/` e PDFs em `data/raw/` estão bloqueados no `.gitignore` para evitar vazamento de credenciais ou material com direitos autorais/dados pessoais.
- Consultas SQL utilizam parâmetros (`%s`) desde o primeiro script.
- `.env.example` contém apenas placeholders fictícios.

---

## Autor

**pedrobastos-dev** — *AI Engineering Student | Applied AI & Generative AI*
- GitHub: [github.com/pedrobastos-dev](https://github.com/pedrobastos-dev)