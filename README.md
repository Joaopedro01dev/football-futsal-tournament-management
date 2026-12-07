# Gerenciamento de torneios de futebol e futsal

Aplicação web para organizar torneios de futebol e futsal. Permite cadastrar torneios, equipes, jogadores, partidas e gols, além de consultar relatórios de artilharia e partidas.

## Tecnologias

- Backend: Python 3, com `http.server` e `sqlite3` (sem dependências externas).
- Banco de dados: SQLite.
- Frontend: HTML, CSS e JavaScript.
- Documentação da API: OpenAPI 3.1 e Swagger UI.

## Como executar

É necessário ter Python 3 instalado.

1. Na raiz do projeto, inicie o backend:

   ```bash
   python -m backend.app
   ```

2. A API ficará disponível em `http://127.0.0.1:8000`. A página interativa da documentação fica em `http://127.0.0.1:8000/docs`.
3. Para abrir a interface web, sirva a pasta `frontend` em outro terminal:

   ```bash
   python -m http.server 5500 --directory frontend
   ```

   Depois, acesse `http://127.0.0.1:5500`.

O banco fica em `database/torneio.db`. O backend cria as tabelas a partir de `database/schema.sql` ao iniciar. Para carregar os dados fictícios de demonstração, rode na raiz do projeto:

```bash
python -c "import sqlite3; from backend.database import initialize_database; from backend.config import DATABASE_PATH; initialize_database(); connection=sqlite3.connect(DATABASE_PATH); connection.executescript(open('database/seed.sql', encoding='utf-8').read()); connection.close()"
```

O seed pode ser executado novamente sem duplicar os registros. Para recriar o banco do zero, pare o backend, exclua `database/torneio.db` e execute o comando acima.

## Principais recursos

- Cadastro e consulta de torneios de futebol e futsal.
- Cadastro de equipes e jogadores e inscrição de equipes em torneios.
- Cadastro de partidas, atualização de resultados e registro de gols.
- Relatórios de artilharia e de partidas com filtros.
- Verificação da disponibilidade da API e do banco de dados.

## Endpoints

As rotas disponíveis podem ser exploradas em `/docs`. A especificação OpenAPI também está disponível em [`openapi.yaml`](openapi.yaml).

| Método | Rota | Descrição |
| --- | --- | --- |
| `GET` | `/api/health` | Verificar a API e o banco |
| `GET`, `POST` | `/api/torneios` | Consultar e cadastrar torneios |
| `DELETE` | `/api/torneios/{id_torneio}` | Excluir torneio e dados dependentes |
| `GET`, `POST` | `/api/equipes` | Consultar e cadastrar equipes |
| `GET` | `/api/torneios/{id_torneio}/equipes` | Consultar equipes inscritas |
| `POST` | `/api/torneios/{id_torneio}/equipes` | Inscrever equipe |
| `DELETE` | `/api/torneios/{id_torneio}/equipes/{id_equipe}` | Remover equipe do torneio |
| `GET`, `POST` | `/api/jogadores` | Consultar e cadastrar jogadores |
| `GET`, `POST` | `/api/partidas` | Consultar e cadastrar partidas |
| `PATCH` | `/api/partidas/{id_partida}/resultado` | Atualizar resultado |
| `GET`, `POST` | `/api/gols` | Consultar e registrar gols |
| `GET` | `/api/relatorios/artilharia` | Consultar artilharia |
| `GET` | `/api/relatorios/partidas` | Consultar partidas por filtros |

## Observações

- A API não possui autenticação neste MVP.
- Respostas de sucesso usam `{ "data": ... }`; erros usam `{ "error": { "code": ..., "message": ... } }`.
- O Swagger UI carrega CSS e JavaScript de uma CDN, então precisa de acesso à internet para exibir a documentação. O backend e a especificação OpenAPI são servidos localmente.
