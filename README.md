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

# Instale as dependências
pip install -r requirements.txt

# Configure a chave de API
cp .env.example .env
# Edite o .env e adicione sua GEMINI_API_KEY
```

## Uso

```bash
# Rode a interface web
streamlit run app/main.py
```

Acesse `http://localhost:8501`, faça upload de PDFs no sidebar e pergunte no chat.

**Exemplo de perguntas:**
- *"Quais são as principais contribuições deste paper?"*
- *"What methods are used for text chunking in RAG systems?"*
- *"Compare as abordagens dos artigos sobre embeddings multilíngues."*

## Testes

```bash
pytest
# Com cobertura:
pytest --cov=src --cov-report=term-missing
```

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
├── .env.example
├── requirements.txt
└── pyproject.toml
```

## Limitações e Próximos Passos

**Limitações atuais (v1.0.0):**
- Suporta apenas PDFs (sem DOCX, HTML, etc.)
- Vector store local — não compartilhável entre máquinas
- Sem histórico de conversas persistido entre sessões

**Próximos passos:**
- Suporte a múltiplos formatos de documento
- Filtro de busca por fonte específica
- Comparação direta entre dois artigos
- Resumo automático ao indexar novo documento
- Deploy em nuvem com vector store remoto

## Licença

MIT
