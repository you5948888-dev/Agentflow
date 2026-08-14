"""AgentFlow 向量存储使用示例"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.vectorstore import VectorStoreFactory

def example_chroma():
    """ChromaDB示例"""
    print("=== ChromaDB示例 ===")
    
    # 创建ChromaDB实例
    store = VectorStoreFactory.create("chroma")
    
    # 创建集合
    store.create_collection("example_collection", dimension=4)
    
    # 添加向量
    store.add(
        ids=["doc1", "doc2", "doc3"],
        contents=["人工智能简介", "机器学习基础", "深度学习应用"],
        embeddings=[
            [0.1, 0.2, 0.3, 0.4],
            [0.5, 0.6, 0.7, 0.8],
            [0.9, 0.1, 0.2, 0.3],
        ],
        metadatas=[
            {"category": "AI", "source": "textbook"},
            {"category": "ML", "source": "course"},
            {"category": "DL", "source": "paper"},
        ],
    )
    
    # 搜索相似向量
    query_embedding = [0.1, 0.2, 0.3, 0.4]
    results = store.search(query_embedding, top_k=2)
    
    print("搜索结果:")
    for result in results:
        print(f"  ID: {result.id}")
        print(f"  内容: {result.content}")
        print(f"  相似度: {result.score:.4f}")
        print(f"  元数据: {result.metadata}")
        print()
    
    # 统计信息
    print(f"集合中的向量数量: {store.count()}")
    
    # 清理
    store.drop_collection("example_collection")
    print("示例完成!")

def example_milvus():
    """Milvus示例（需要Milvus服务）"""
    print("=== Milvus示例 ===")
    print("注意: 需要先启动Milvus服务")
    print("运行: bash scripts/start_milvus.sh")
    print()
    
    try:
        # 创建Milvus实例
        store = VectorStoreFactory.create("milvus")
        
        # 创建集合
        store.create_collection("example_collection", dimension=4)
        
        # 添加向量
        store.add(
            ids=["doc1", "doc2"],
            contents=["测试文档1", "测试文档2"],
            embeddings=[[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]],
        )
        
        # 搜索
        results = store.search([0.1, 0.2, 0.3, 0.4], top_k=1)
        print(f"Milvus搜索结果: {len(results)} 条")
        
        # 清理
        store.drop_collection("example_collection")
        store.close()
        print("Milvus示例完成!")
        
    except Exception as e:
        print(f"Milvus连接失败: {e}")
        print("请确保Milvus服务正在运行")

if __name__ == "__main__":
    example_chroma()
    print("\n" + "="*50 + "\n")
    example_milvus()
