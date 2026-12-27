import os
import sys

import psycopg
from dotenv import load_dotenv

# Lê o arquivo .env da raiz e coloca as chaves em os.environ
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("ERRO: variável DATABASE_URL não encontrada no arquivo .env.")
    sys.exit(1)


def main() -> None:
    try:
        # connect_timeout evita que o script fique travado sem resposta em caso de falha de rede
        with psycopg.connect(DATABASE_URL, connect_timeout=15) as conn:
            with conn.cursor() as cur:
                # 1) Confirma conexão, banco, usuário e versão do servidor
                cur.execute("SELECT current_database(), current_user, version();")
                db_name, db_user, pg_version = cur.fetchone()
                print(f"Conexão OK | Banco: {db_name} | Usuário: {db_user}")
                print(f"Servidor: {pg_version.split(',')[0]}")

                # 2) Ativa a extensão pgvector neste banco (idempotente: não falha se já existir)
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
                conn.commit()

                # 3) Confirma no catálogo interno do PostgreSQL se a extensão está ativa
                cur.execute(
                    "SELECT extname, extversion FROM pg_extension WHERE extname = %s;",
                    ("vector",),
                )
                ext = cur.fetchone()
                if not ext:
                    print("ERRO: a extensão 'vector' não apareceu em pg_extension.")
                    sys.exit(1)

                print(f"pgvector OK | {ext[0]} v{ext[1]}")

                # 4) Valida o operador de distância cosseno (<=>) diretamente no banco:
                #    - vetores iguais: distância 0.0
                #    - vetores perpendiculares (sem relação): distância 1.0
                cur.execute(
                    """
                    SELECT
                        '[1, 0, 0]'::vector <=> '[1, 0, 0]'::vector AS identicos,
                        '[1, 0, 0]'::vector <=> '[0, 1, 0]'::vector AS ortogonais;
                    """
                )
                dist_identicos, dist_ortogonais = cur.fetchone()
                print(
                    f"Distância cosseno OK | idênticos={dist_identicos:.2f} "
                    f"| ortogonais={dist_ortogonais:.2f}"
                )

    except psycopg.Error as exc:
        print(f"Erro de banco de dados ({type(exc).__name__}): {exc}")
        sys.exit(1)
    except UnicodeDecodeError as exc:
        print(f"Erro de encoding: {exc}. Confira se o .env foi salvo em UTF-8.")
        sys.exit(1)


if __name__ == "__main__":
    main()