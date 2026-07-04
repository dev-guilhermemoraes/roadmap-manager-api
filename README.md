# Learning Roadmap Manager - API

## Apresentação

API Rest desenvolvida em Python com Flask para gerenciamento de aprendizado, seus tópicos e subtópicos. Permite criar caminhos de estudo personalizados, acompanhar progresso e organizar checklists de atividades.

Este projeto é o **backend** do sisteme Learning Roadmap Manager, entregue como MVP da primeira fase da pós-graduação em Engenharia de Software.

## Tecnologias

  - **Python 3.11**
  - **Flask** - framework web
  - **Flask-OpenAPI3** - Documentação Swagger automática
  - **Flask-CORS** - suporte a requisições cross-origin
  - **Pydantic** - validação de dados
  - **SQLite** - banco de dados

## Estrutura do Projeto
```
roadmap-manager-api/
├── app/
│   ├── __init__.py    # Configuração da aplicação Flask
│   ├── models.py      # Definição do banco de dados
│   └── routes.py      # Todas as rotas da API
├── run.py             # Ponto de entrada da aplicação
└── requirements.txt   # Dependências do projeto
```
## Instalação

### Pré-Requisitos

 - Python 3.11 ou superior
 - pip instalado

 ### Passos

 1. Clone o repositório:
 ```bash
 git clone https://github.com/dev-guilhermemoraes/roadmap-manager-api.git
cd roadmap-manager-api
```

2. Crie e ative o ambiente virtual
```bash
python -m venv venv
venv\Scriptis\activate
```

3. Instale as dependências
```bash
pip install flask flask-cors "flask-openapi3[swagger]" pydantic
```

4. Execute a aplicação
```bash
python run.py
```

O servidor será iniciado em `http://127.0.0.1:5000`.

## Documentação da API

Após iniciar o servidor, acesse a documentação Swagger em:

http://127.0.0.1:5000/openapi/swagger

## Rotas disponíveis

### Roadmaps
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/` | Apresentação da API |
| POST | `/roadmap` | Criar um novo roadmap |
| GET | `/roadmaps` | Listar todos os roadmaps |
| DELETE | `/roadmap/{id}` | Deletar um roadmap |

### Topics
| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/topic` | Criar um novo tópico |
| GET | `/topics/{roadmap_id}` | Listar tópicos de um roadmap |
| PATCH | `/topic/{id}` | Atualizar status, progresso e comentário |
| DELETE | `/topic/{id}` | Deletar um tópico |

### Subtopics
| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/subtopic` | Criar um novo subtópico |
| GET | `/subtopics/{topic_id}` | Listar subtópicos de um tópico |
| PATCH | `/subtopic/{id}` | Marcar subtópico como feito/não feito |
| DELETE | `/subtopic/{id}` | Deletar um subtópico |

## Banco de dados

O SQLite é criado automaticamente ao iniciar a aplicação. Três tabelas relacionadas:

- **roadmaps** — caminhos de aprendizado
- **topics** — tópicos de cada roadmap (relacionado via `roadmap_id`)
- **subtopics** — checklist de atividades de cada tópico (relacionado via `topic_id`)

O progresso de cada tópico é calculado automaticamente com base nos subtópicos marcados como concluídos.

## Autor

Guilherme Botin Moraes — Pós-Graduação em Engenharia de Software

