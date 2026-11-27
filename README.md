# Cross-border E-commerce After-sales RAG

## 1. Project Overview

This project implements a local Retrieval-Augmented Generation (RAG) system for cross-border e-commerce after-sales support.

The system retrieves relevant information from after-sales policy documents and generates answers based on the retrieved content.

It aims to help customer service staff answer questions about:

- Return and refund policies
- Product damage and missing items
- Shipping delays
- Exchange policies

## 2. RAG Pipeline

The system follows a basic RAG workflow:

1. Document Loading
2. Text Chunking
3. Text Embedding
4. Vector Storage
5. Similarity Retrieval
6. LLM-based Answer Generation

The generated answers should be grounded in retrieved policy documents and include relevant source references.

## 3. Project Structure

- `app/`: Application source code
- `app/rag/`: Core RAG modules
- `data/raw/`: Original after-sales policy documents
- `data/processed/`: Processed text and chunks
- `storage/`: Local vector index storage
- `tests/`: Module tests

## 4. Environment Setup

Python 3.11 is recommended.

Install dependencies:

    pip install -r requirements.txt

Configure API keys in `.env` before running the application.

## 5. Project Status

Currently under development. The initial stage focuses on implementing and testing each component of the RAG pipeline independently.
