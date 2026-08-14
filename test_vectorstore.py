"""测试向量存储模块"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.vectorstore import VectorStoreFactory, ChromaVectorStore

def test_chroma():
    """测试ChromaDB向量存储"""
    print("测试ChromaDB向量存储...")
    
    # 创建ChromaDB实例
    store = VectorStoreFactory.create("chroma")
    
    # 创建集合
    store.create_collection("test_collection", dimension=4)
    
    # 添加向量
    store.add(
        ids=["1", "2", "3"],
        contents=["hello", "world", "test"],
        embeddings=[[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8], [0.9, 0.1, 0.2, 0.3]],
    )
    
    # 搜索
    results = store.search(query_embedding=[0.1, 0.2, 0.3, 0.4], top_k=2)
    print(f"搜索结果: {len(results)} 条")
    for result in results:
        print(f"  ID: {result.id}, 内容: {result.content}, 分数: {result.score:.4f}")
    
    # 计数
    count = store.count()
    print(f"向量数量: {count}")
    
    # 删除
    store.delete(["1"])
    print(f"删除后数量: {store.count()}")
    
    # 清理
    store.drop_collection("test_collection")
    print("ChromaDB测试完成!")

if __name__ == "__main__":
    test_chroma()
