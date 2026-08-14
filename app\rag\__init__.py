"""RAG引擎 (借鉴RAGFlow)"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class Document:
    """文档"""
    id: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: List[float] = field(default_factory=list)


@dataclass
class Chunk:
    """文档分块"""
    id: str
    document_id: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: List[float] = field(default_factory=list)
    score: float = 0.0


class RAGEngine:
    """RAG引擎 (借鉴RAGFlow)
    
    功能：
    1. 文档解析
    2. 智能分块
    3. 向量化
    4. 混合检索
    5. 引用溯源
    """
    
    def __init__(self, vector_store=None, embedding_model=None):
        self.vector_store = vector_store
        self.embedding_model = embedding_model
        self.documents: Dict[str, Document] = {}
        self.chunks: Dict[str, Chunk] = {}
    
    def add_document(self, doc_id: str, content: str, metadata: Dict[str, Any] = None) -> List[Chunk]:
        """添加文档"""
        doc = Document(id=doc_id, content=content, metadata=metadata or {})
        self.documents[doc_id] = doc
        
        # 智能分块
        chunks = self._split_document(doc)
        
        # 向量化
        if self.embedding_model:
            for chunk in chunks:
                chunk.embedding = self._get_embedding(chunk.content)
        
        # 存储到向量库
        if self.vector_store:
            self._store_chunks(chunks)
        
        return chunks
    
    def _split_document(self, doc: Document, chunk_size: int = 500, overlap: int = 50) -> List[Chunk]:
        """智能分块"""
        chunks = []
        content = doc.content
        paragraphs = content.split('\n\n')
        
        current_chunk = ""
        chunk_index = 0
        
        for paragraph in paragraphs:
            if len(current_chunk) + len(paragraph) <= chunk_size:
                current_chunk += paragraph + "\n\n"
            else:
                if current_chunk:
                    chunk = Chunk(
                        id=f"{doc.id}_chunk_{chunk_index}",
                        document_id=doc.id,
                        content=current_chunk.strip(),
                        metadata={"chunk_index": chunk_index},
                    )
                    chunks.append(chunk)
                    chunk_index += 1
                current_chunk = paragraph + "\n\n"
        
        if current_chunk:
            chunk = Chunk(
                id=f"{doc.id}_chunk_{chunk_index}",
                document_id=doc.id,
                content=current_chunk.strip(),
                metadata={"chunk_index": chunk_index},
            )
            chunks.append(chunk)
        
        for chunk in chunks:
            self.chunks[chunk.id] = chunk
        
        return chunks
    
    def _get_embedding(self, text: str) -> List[float]:
        """获取向量"""
        if self.embedding_model:
            return self.embedding_model.embed(text)
        return []
    
    def _store_chunks(self, chunks: List[Chunk]):
        """存储到向量库"""
        if self.vector_store:
            ids = [c.id for c in chunks]
            contents = [c.content for c in chunks]
            embeddings = [c.embedding for c in chunks]
            metadatas = [c.metadata for c in chunks]
            self.vector_store.add(ids, contents, embeddings, metadatas)
    
    def search(self, query: str, top_k: int = 5, search_type: str = "hybrid") -> List[Chunk]:
        """搜索 (混合检索)"""
        if search_type == "hybrid":
            return self._hybrid_search(query, top_k)
        elif search_type == "vector":
            return self._vector_search(query, top_k)
        elif search_type == "keyword":
            return self._keyword_search(query, top_k)
        else:
            return self._hybrid_search(query, top_k)
    
    def _hybrid_search(self, query: str, top_k: int) -> List[Chunk]:
        """混合检索 (向量 + 关键词)"""
        vector_results = self._vector_search(query, top_k * 2)
        keyword_results = self._keyword_search(query, top_k * 2)
        merged = self._merge_results(vector_results, keyword_results)
        return merged[:top_k]
    
    def _vector_search(self, query: str, top_k: int) -> List[Chunk]:
        """向量检索"""
        if not self.vector_store or not self.embedding_model:
            return []
        
        query_embedding = self._get_embedding(query)
        results = self.vector_store.search(query_embedding, top_k)
        
        chunks = []
        for result in results:
            if result.id in self.chunks:
                chunk = self.chunks[result.id]
                chunk.score = result.score
                chunks.append(chunk)
        
        return chunks
    
    def _keyword_search(self, query: str, top_k: int) -> List[Chunk]:
        """关键词检索"""
        results = []
        query_lower = query.lower()
        
        for chunk in self.chunks.values():
            if query_lower in chunk.content.lower():
                chunk.score = 1.0
                results.append(chunk)
        
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:top_k]
    
    def _merge_results(self, vector_results: List[Chunk], keyword_results: List[Chunk], k: int = 60) -> List[Chunk]:
        """合并结果 (RRF算法)"""
        scores = {}
        
        for rank, chunk in enumerate(vector_results):
            if chunk.id not in scores:
                scores[chunk.id] = 0
            scores[chunk.id] += 1 / (k + rank)
        
        for rank, chunk in enumerate(keyword_results):
            if chunk.id not in scores:
                scores[chunk.id] = 0
            scores[chunk.id] += 1 / (k + rank)
        
        sorted_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
        
        result_chunks = []
        for chunk_id in sorted_ids:
            if chunk_id in self.chunks:
                chunk = self.chunks[chunk_id]
                chunk.score = scores[chunk_id]
                result_chunks.append(chunk)
        
        return result_chunks
    
    def get_document_chunks(self, doc_id: str) -> List[Chunk]:
        """获取文档的所有分块"""
        return [c for c in self.chunks.values() if c.document_id == doc_id]
    
    def delete_document(self, doc_id: str):
        """删除文档"""
        if doc_id in self.documents:
            del self.documents[doc_id]
        
        chunk_ids = [c.id for c in self.chunks.values() if c.document_id == doc_id]
        for chunk_id in chunk_ids:
            if chunk_id in self.chunks:
                del self.chunks[chunk_id]
        
        if self.vector_store and chunk_ids:
            self.vector_store.delete(chunk_ids)


_rag_engine = None


def get_rag_engine(vector_store=None, embedding_model=None) -> RAGEngine:
    """获取全局RAG引擎"""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine(vector_store, embedding_model)
    return _rag_engine
