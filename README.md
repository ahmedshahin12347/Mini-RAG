::: {align="center"}
# 🧠 Mini-RAG

### A Modular, Async Retrieval-Augmented Generation Backend

Build a knowledge base from your documents, retrieve relevant context
with vector search, and generate grounded answers using configurable LLM
providers.

`<br/>`{=html}

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Async_API-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-Motor-47A248?style=for-the-badge&logo=mongodb&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-Vector_Search-DC244C?style=for-the-badge&logo=qdrant&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)

![OpenAI](https://img.shields.io/badge/OpenAI-Responses_API-412991?style=flat-square&logo=openai&logoColor=white)
![Cohere](https://img.shields.io/badge/Cohere-Provider-39594D?style=flat-square)
![Pydantic](https://img.shields.io/badge/Pydantic-Validation-E92063?style=flat-square&logo=pydantic&logoColor=white)
![Swagger](https://img.shields.io/badge/Swagger-API_Docs-85EA2D?style=flat-square&logo=swagger&logoColor=black)

`<br/>`{=html}

**[Features](#-features) · [Architecture](#-architecture) ·
[Workflow](#-rag-workflow) · [API](#-api-overview) ·
[Setup](#-getting-started) · [Roadmap](#-roadmap)**
:::

------------------------------------------------------------------------

> **Project background:** Mini-RAG started as a learning project based
> on the educational [mini-rag
> project](https://github.com/bakrianoo/mini-rag) by Abu Bakr Soliman. I
> used it as a starting point to study the concepts, then independently
> researched and implemented the ideas, made architectural decisions,
> and adapted parts of the implementation using current documentation.
> This repository reflects my own learning, implementation work, and
> extensions; it is not presented as the original course project.

## ✨ Features

-   **End-to-end RAG workflow** --- upload documents, process their
    text, split it into chunks, generate embeddings, index them,
    retrieve relevant context, and generate answers.
-   **Async API and database access** --- built with FastAPI and
    asynchronous MongoDB access through Motor.
-   **LLM abstraction** --- a shared interface and factory for selecting
    the implemented OpenAI and Cohere providers.
-   **OpenAI Responses API** --- the OpenAI provider uses the Responses
    API rather than the older Chat Completions API.
-   **Independent model configuration** --- generation and embedding
    providers/models can be configured independently.
-   **Vector database abstraction** --- a vector database interface and
    factory, with Qdrant as the currently implemented provider.
-   **Multiple document formats** --- supports PDF, DOCX, and TXT
    ingestion.
-   **Configurable chunking** --- fixed-size text chunks with overlap;
    chunk size and overlap can be configured.
-   **Semantic retrieval** --- vector similarity search with
    configurable Top-K retrieval.
-   **Context-grounded answers** --- retrieved document context is
    passed to the generation model; chat history is supported, and the
    prompt instructs the model to acknowledge when the available context
    is insufficient.
-   **Prompt templates with localization structure** --- English and
    Arabic locale directories are present in the project.
-   **Interactive API documentation** --- explore and manually test
    endpoints through Swagger UI.

## 🧱 Architecture

Mini-RAG separates API routing, application logic, data models, and
external AI/vector-store integrations.

  -----------------------------------------------------------------------
  Layer                               Responsibility
  ----------------------------------- -----------------------------------
  `routes/`                           Defines the HTTP API and
                                      request/response schemas

  `controller/`                       Coordinates application workflows
                                      for upload, processing, and NLP
                                      operations

  `model/`                            Contains MongoDB-facing models,
                                      database schemes, and enums

  `stores/llm/`                       Defines the LLM interface, provider
                                      factory, provider implementations,
                                      and prompt templates

  `stores/vectordb/`                  Defines the vector database
                                      interface, factory, and provider
                                      implementations

  `helper/`                           Holds application configuration
                                      utilities

  `assets/`                           Stores local application assets,
                                      including uploaded files and local
                                      vector-store data
  -----------------------------------------------------------------------

### Design patterns and decisions

-   **Factory pattern for LLMs:** provider selection is separated from
    the application workflow through `LLMFactory` and `InterfaceLLM`.
-   **Factory pattern for vector databases:** vector-store integration
    is abstracted behind `InterfaceVectorDB` and `VectordbFactory`.
    Qdrant is the current implementation; other providers are not
    claimed as implemented.
-   **Separation of concerns:** routes, controllers, models, and stores
    have distinct responsibilities.
-   **Pydantic schemas and settings:** used for validation and
    application configuration.
-   **Async-first backend:** FastAPI endpoints and MongoDB operations
    are designed around asynchronous execution.
-   **Configurable chunking and retrieval:** chunk size, overlap, and
    Top-K retrieval can be adjusted.

## 🔄 RAG workflow

``` mermaid
flowchart TD
    A[Document upload] --> B[File validation]
    B --> C[Text extraction]
    C --> D[Chunking with overlap]
    D --> E[(MongoDB: assets and chunks)]
    E --> F[Embedding generation]
    F --> G[(Qdrant vector index)]

    H[User question] --> I[Question embedding]
    I --> J[Global semantic vector search]
    G --> J
    J --> K[Retrieve Top-K chunks]
    K --> L[Build prompt with context and chat history]
    L --> M[Configured generation provider]
    M --> N[Grounded response]
```

### Retrieval behavior

The current implementation performs semantic search across the indexed
documents in the Qdrant collection. Retrieval is **global**, rather than
filtered by `project_id`.

Assets and chunks are associated with project IDs in MongoDB for
organization and application workflows. However, the current vector
search is not restricted to a single project. This allows a question to
retrieve relevant information from documents associated with different
projects.

## 🛠️ Technology stack

  Area                             Technologies
  -------------------------------- -----------------------------
  API                              FastAPI, Uvicorn
  Validation and settings          Pydantic, Pydantic Settings
  Primary database                 MongoDB, Motor, PyMongo
  Vector database                  Qdrant
  LLM integrations                 OpenAI, Cohere
  Document extraction              PyPDF, `docx2txt`
  Text splitting                   LangChain Text Splitters
  File operations                  `aiofiles`
  Containerized database service   Docker Compose

### LLM provider support

  -----------------------------------------------------------------------
  Provider / integration              Current status
  ----------------------------------- -----------------------------------
  OpenAI                              Implemented provider; uses the
                                      Responses API

  Cohere                              Implemented provider

  Groq                                Tested through an OpenAI-compatible
                                      endpoint using the OpenAI provider

  Ollama                              Tested through an OpenAI-compatible
                                      endpoint using the OpenAI provider
  -----------------------------------------------------------------------

Groq and Ollama are not separate native provider implementations in the
current factory. They are accessed through the OpenAI-compatible
integration by configuring the compatible API endpoint.

### Vector database support

  Vector database         Current status
  ----------------------- ------------------------------
  Qdrant                  Implemented
  PostgreSQL + pgvector   Planned; not implemented yet

The vector database interface and factory provide an extension point for
additional providers. Adding another database still requires
implementing its provider and registering it in the factory.

## 📁 Project structure

The following tree focuses on source code and configuration. Runtime
data, uploaded documents, caches, and generated database files are
intentionally omitted.

``` text
Mini-RAG/
├── docker/
│   ├── .env.example
│   ├── .gitignore
│   └── docker-compose.yml
│
├── src/
│   ├── assets/
│   │   ├── database/
│   │   └── uploaded_files/
│   │
│   ├── controller/
│   │   ├── baseController.py
│   │   ├── dataController.py
│   │   ├── nlpController.py
│   │   └── processController.py
│   │
│   ├── helper/
│   │   └── configurations.py
│   │
│   ├── model/
│   │   ├── db_scheme/
│   │   │   ├── asset.py
│   │   │   ├── chunk.py
│   │   │   ├── project.py
│   │   │   └── retreived_document.py
│   │   ├── Enum/
│   │   ├── assetModel.py
│   │   ├── baseDataModel.py
│   │   ├── chunkModel.py
│   │   └── projectModel.py
│   │
│   ├── routes/
│   │   ├── schemes/
│   │   │   ├── data_scheme.py
│   │   │   └── nlp_scheme.py
│   │   ├── base_routes.py
│   │   ├── data_routes.py
│   │   └── nlp_routes.py
│   │
│   ├── stores/
│   │   ├── llm/
│   │   │   ├── providers/
│   │   │   │   ├── CohereProvider.py
│   │   │   │   └── OpenAiProvider.py
│   │   │   ├── templates/
│   │   │   │   ├── localies/
│   │   │   │   │   ├── ar/
│   │   │   │   │   └── en/
│   │   │   │   └── template_parser.py
│   │   │   ├── InterfaceLLM.py
│   │   │   ├── LLMEnum.py
│   │   │   └── LLMFactory.py
│   │   │
│   │   └── vectordb/
│   │       ├── providers/
│   │       │   └── QdrantdbProvider.py
│   │       ├── InterfaceVectorDB.py
│   │       ├── VectordbEnum.py
│   │       └── VectordbFactory.py
│   │
│   ├── .env.example
│   ├── main.py
│   └── requirements.txt
│
└── README.md
```

## 🔌 API overview

The API is organized around data ingestion and NLP operations.

  -----------------------------------------------------------------------------------------
  Method                  Endpoint                                  Purpose
  ----------------------- ----------------------------------------- -----------------------
  `POST`                  `/api/v1/data/upload/{project_id}`        Upload a document
                                                                    associated with a
                                                                    project

  `POST`                  `/api/v1/data/process/{project_id}`       Extract and split
                                                                    document text into
                                                                    chunks

  `POST`                  `/api/v1/nlp/index/push/{project_id}`     Generate embeddings and
                                                                    push chunks to the
                                                                    vector database

  `GET`                   `/api/v1/nlp/index/info/{project_id}`     Retrieve vector index
                                                                    information

  `POST`                  `/api/v1/nlp/index/search/{project_id}`   Perform semantic vector
                                                                    search

  `POST`                  `/api/v1/nlp/index/answer/{project_id}`   Retrieve context and
                                                                    generate an answer
  -----------------------------------------------------------------------------------------

Interactive API documentation is available through Swagger UI:

**http://localhost:5000/docs**

> The `{project_id}` path parameter is part of the current API routes.
> Vector retrieval itself is global and is not filtered by that project
> ID.

## 🚀 Getting started

### Prerequisites

-   Python installed (use a version compatible with the pinned
    dependencies).
-   Docker and Docker Compose.
-   API credentials for the LLM provider(s) you intend to use.

### 1. Clone the repository

``` bash
git clone https://github.com/ahmedshahin12347/Mini-RAG.git
cd Mini-RAG
```

### 2. Configure the application environment

Create the application environment file from the example:

``` bash
cd src
```

On Windows PowerShell:

``` powershell
Copy-Item .env.example .env
```

On macOS / Linux:

``` bash
cp .env.example .env
```

Set the required values in `src/.env`, including the database connection
settings and the LLM/provider configuration required by your setup. Use
the variable names documented in `.env.example`; do not commit real
credentials.

### 3. Install Python dependencies

Run this from the `src/` directory:

``` bash
pip install -r requirements.txt
```

### 4. Start MongoDB with Docker Compose

Open another terminal at the repository root and run:

``` bash
cd docker
```

On Windows PowerShell:

``` powershell
Copy-Item .env.example .env
docker compose up -d
```

On macOS / Linux:

``` bash
cp .env.example .env
docker compose up -d
```

Update the Docker environment values before starting the service. The
application's MongoDB connection settings in `src/.env` must match the
database service configuration.

### 5. Run the FastAPI application

From the `src/` directory:

``` bash
uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

Open **http://localhost:5000/docs** to explore and manually try the
available endpoints.

## 🧭 Typical usage workflow

Use Swagger UI to run the ingestion and question-answering flow:

1.  **Upload** a PDF, DOCX, or TXT file using the upload endpoint.
2.  **Process** the uploaded file to extract text and create chunks.
3.  **Index** the chunks by generating embeddings and storing them in
    Qdrant.
4.  **Search** the indexed documents to inspect retrieved results.
5.  **Ask** a question and receive an answer generated from the
    retrieved context.

The exact request fields are documented by the Swagger schemas exposed
by the running application.

## 🦙 Using Ollama or another OpenAI-compatible endpoint

The OpenAI provider can be configured to communicate with an
OpenAI-compatible API endpoint. This was used to test integrations such
as Ollama and Groq without implementing separate native providers for
them.

For Ollama, the model server can run on another machine or hosted
environment. Configure the compatible base URL and model settings in the
application environment according to the endpoint you expose. Protect
any publicly exposed endpoint and never publish access tokens or private
URLs containing credentials.

## 🧪 Testing and evaluation status

-   **Current testing:** manual testing through Swagger UI, submitting
    requests and inspecting the returned results.
-   **Automated tests:** no automated test suite is currently included.
-   **RAG evaluation:** no formal retrieval or answer-quality evaluation
    has been performed yet.

There are currently no reported benchmark results or evaluation metrics
for retrieval quality, answer faithfulness, or latency.

## 🛣️ Roadmap

Potential next development steps include:

-   Add PostgreSQL as an additional persistence option using SQLAlchemy
    and Alembic.
-   Implement a PostgreSQL + pgvector vector database provider.
-   Explore improved chunking strategies and alternative RAG approaches.
-   Add reranking to improve the relevance of retrieved context.
-   Introduce a repeatable RAG evaluation process and metrics.
-   Add automated tests for key application workflows.
-   Consider response streaming.
-   Improve centralized error handling.
-   Add authentication and authorization if the application evolves to
    support multiple users.

These are planned improvements, not features currently claimed as
implemented.

## ⚠️ Current scope

-   Qdrant is the implemented vector database provider.
-   OpenAI and Cohere are the implemented LLM providers.
-   Groq and Ollama have been tested through the OpenAI-compatible
    integration.
-   Vector retrieval searches globally across indexed documents rather
    than applying a project-level filter.
-   Testing has been manual through Swagger UI; automated tests and
    formal RAG evaluation have not yet been added.
-   Authentication, authorization, and streaming responses are not
    currently implemented.

## 🙏 Acknowledgments

Thanks to [Abu Bakr Soliman](https://github.com/bakrianoo) for the
educational [mini-rag project](https://github.com/bakrianoo/mini-rag),
which served as the starting point for this learning and implementation
journey.

This repository documents my own implementation work, independent
research, technical decisions, and adaptations made while learning and
extending the project.
