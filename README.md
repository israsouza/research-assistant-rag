# Research Assistant RAG

Assistente de pesquisa pessoal baseado em **Retrieval Augmented Generation (RAG)**. Faça upload de papers e artigos acadêmicos em pt-BR ou English e consulte sua base de conhecimento via chat em linguagem natural.

## Funcionalidades

- Upload de múltiplos PDFs (qualquer idioma)
- Busca semântica multilíngue com embeddings locais
- Respostas contextualizadas com citação das fontes
- Remoção individual de documentos indexados
- Interface web via Streamlit

## Arquitetura

```
PDF Upload
    └─► loader.py       → extração de texto
    └─► chunker.py      → divisão em chunks com overlap
    └─► store.py        → ChromaDB + embeddings (sentence-transformers)
                               ↕
Pergunta → busca semântica → Gemini API → Resposta + Fontes citadas
                               ↕
                        app/main.py (Streamlit)
```

## Tecnologias

| Componente | Tecnologia |
|---|---|
| LLM | Google Gemini 2.5 Flash Lite |
| Embeddings | `paraphrase-multilingual-MiniLM-L12-v2` (local) |
| Vector Store | ChromaDB (persistência local) |
| Extração PDF | pdfplumber |
| Interface | Streamlit |
| Testes | pytest + pytest-cov |

## Pré-requisitos

- Python 3.10+
- Chave de API do Google Gemini ([obter aqui](https://aistudio.google.com))

## Instalação

```bash
# Clone o repositório
git clone https://github.com/israsouza/research-assistant-rag.git
cd research-assistant-rag

# Crie e ative um ambiente virtual
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# .venv\Scripts\activate    # Windows

# Instale as dependências
make install
# ou: pip install -r requirements.txt

# Configure a chave de API
cp .env.example .env
# Edite o .env e adicione sua GEMINI_API_KEY
```

## Uso

```bash
make run
# ou: streamlit run app/main.py
```

Acesse `http://localhost:8501`, faça upload de PDFs no sidebar e pergunte no chat.

**Exemplo de perguntas:**
- *"Quais são as principais contribuições deste paper?"*
- *"What methods are used for text chunking in RAG systems?"*
- *"Compare as abordagens dos artigos sobre embeddings multilíngues."*

## Testes

```bash
make test
# Com cobertura:
make coverage
```

## Comandos Disponíveis (Makefile)

| Comando | Descrição |
|---|---|
| `make install` | Instala todas as dependências |
| `make run` | Inicia a interface Streamlit |
| `make test` | Executa os testes unitários |
| `make coverage` | Testes com relatório de cobertura |
| `make format` | Formata o código com Black |
| `make lint` | Verifica formatação sem alterar |

## Estrutura do Projeto

```
├── src/
│   ├── ingestion/
│   │   ├── loader.py       # Extração de texto de PDFs
│   │   └── chunker.py      # Divisão de texto em chunks
│   ├── vectorstore/
│   │   └── store.py        # ChromaDB + busca semântica
│   ├── llm/
│   │   └── client.py       # Cliente Gemini API
│   └── rag/
│       └── pipeline.py     # Orquestração do fluxo RAG
├── app/
│   └── main.py             # Interface Streamlit
├── tests/                  # Testes unitários (36 casos)
├── data/
│   └── papers/             # PDFs indexados (ignorado pelo git)
├── Makefile
├── .env.example
├── requirements.txt
├── pyproject.toml
└── LICENSE
```

## Como a IA Acelerou Este Projeto

Este projeto foi desenvolvido com o auxílio do **Claude Code (Sonnet 4.6)** como par de programação ao longo de todas as unidades do laboratório.

### Desafios superados com IA

O maior desafio foi projetar a **arquitetura de camadas** do sistema RAG sem criar acoplamento entre os módulos. A IA ajudou a identificar que `RAGPipeline` deveria ser o único ponto de integração entre ingestão, vector store e LLM — os módulos individuais não se conhecem, o que facilita testes e substituições futuras.

Outro ponto crítico foi a escolha do modelo de embeddings: precisava ser multilíngue (suportar pt-BR e English no mesmo índice). A IA sugeriu o `paraphrase-multilingual-MiniLM-L12-v2`, que equilibra qualidade e velocidade sem exigir GPU.

### Ganhos de produtividade

- **Testes unitários (36 casos):** gerados em uma única interação a partir das assinaturas das funções, economizando aproximadamente 2–3 horas de escrita manual.
- **Configuração do ChromaDB com cosine similarity:** a IA identificou o parâmetro `hnsw:space` necessário que não estava na documentação principal.
- **Estrutura de chunks com overlap:** a lógica de `chunk_overlap` e detecção de fronteiras naturais (`\n\n`, `. `) foi refinada iterativamente com a IA, que apontou o risco de cortar frases no meio.

### Decisões arquiteturais influenciadas pela IA

- Usar `@st.cache_resource` no Streamlit para evitar recriar o pipeline (e recarregar o modelo de embeddings) a cada interação do usuário.
- Separar `ingest_file` (um PDF avulso) de `ingest_directory` (lote) no pipeline, antecipando o caso de uso de upload via interface.
- Deduplificação no `add_chunks`: checar IDs existentes antes de inserir evita duplicatas ao reindexar o mesmo arquivo.

### Lições aprendidas

A IA sugere soluções funcionais rapidamente, mas **revisão humana é indispensável**. Em um momento, ela gerou testes que mockavam o ChromaDB de forma incorreta (a interface real usa `get()` com lista de IDs, não com `where=`). O erro só foi detectado ao rodar os testes contra a biblioteca real. Isso reforça: use a IA para acelerar, não para substituir a verificação.

## Variáveis de Ambiente

Crie um arquivo `.env` baseado no `.env.example`:

```
GEMINI_API_KEY=your_api_key_here
```

O arquivo `.env` está no `.gitignore` e **nunca deve ser commitado**.

## Limitações

- Suporta apenas PDFs (sem DOCX, HTML, etc.)
- Vector store local — não compartilhável entre máquinas sem copiar `data/chroma/`
- Sem histórico de conversas persistido entre sessões
- Sem suporte a PDFs escaneados (imagens) — apenas PDFs com texto selecionável

## Próximos Passos

- Suporte a múltiplos formatos de documento (DOCX, TXT, HTML)
- Filtro de busca por fonte específica no chat
- Comparação direta entre dois artigos
- Resumo automático ao indexar novo documento
- Deploy em nuvem com vector store remoto (ex: Pinecone, Qdrant)
- Histórico de conversas persistido com SQLite

## Licença

[MIT](LICENSE) © 2025 Israel Barbosa
