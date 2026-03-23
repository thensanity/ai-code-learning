# RAG Foundations

Retrieval-augmented generation improves answer quality by retrieving relevant knowledge before generation instead of forcing the language model to rely only on its parametric memory.

The usual pipeline is document ingestion, chunking, embedding or lexical indexing, retrieval, optional reranking, and answer generation from the selected context.

RAG reduces hallucination because the model can point to grounded supporting text, but the quality still depends on chunking, retrieval accuracy, and prompt design.
