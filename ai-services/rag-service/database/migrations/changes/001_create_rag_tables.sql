--liquibase formatted sql

--changeset intelligent-rewards:001-create-rag-tables

CREATE TABLE documents (
    id UUID PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    content_type VARCHAR(100) NOT NULL,
    size_bytes BIGINT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'UPLOADED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_documents_size
        CHECK (size_bytes > 0),

    CONSTRAINT chk_documents_status
        CHECK (status IN (
            'UPLOADED',
            'EXTRACTED',
            'CHUNKED',
            'EMBEDDED',
            'FAILED'
        ))
);

CREATE TABLE document_chunks (
    id UUID PRIMARY KEY,
    document_id UUID NOT NULL,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    token_count INTEGER,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_document_chunks_document
        FOREIGN KEY (document_id)
        REFERENCES documents(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_document_chunk_index
        UNIQUE (document_id, chunk_index),

    CONSTRAINT chk_document_chunk_index
        CHECK (chunk_index >= 0)
);

CREATE TABLE document_embeddings (
    id UUID PRIMARY KEY,
    chunk_id UUID NOT NULL UNIQUE,
    embedding VECTOR(1536) NOT NULL,
    embedding_model VARCHAR(100) NOT NULL,
    dimensions INTEGER NOT NULL DEFAULT 1536,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_document_embeddings_chunk
        FOREIGN KEY (chunk_id)
        REFERENCES document_chunks(id)
        ON DELETE CASCADE,

    CONSTRAINT chk_document_embedding_dimensions
        CHECK (dimensions = 1536)
);

CREATE INDEX idx_documents_status
    ON documents(status);

CREATE INDEX idx_document_chunks_document_id
    ON document_chunks(document_id);

CREATE INDEX idx_document_embeddings_vector
    ON document_embeddings
    USING HNSW (embedding vector_cosine_ops);

--rollback DROP TABLE document_embeddings;
--rollback DROP TABLE document_chunks;
--rollback DROP TABLE documents;
