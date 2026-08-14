"""AI模型使用示例"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.ai_models import ModelManager, get_model_manager
from app.ai_models.clients import TextClient, EmbeddingClient, MultimodalClient
from app.ai_models.types import ModelType


async def example_model_manager():
    """模型管理器示例"""
    print("=== AI模型管理器示例 ===")
    
    # 获取模型管理器
    manager = get_model_manager()
    
    # 列出所有提供商
    print("\n1. 提供商列表:")
    providers = manager.list_providers()
    for provider in providers:
        print(f"  - {provider['name']}: {provider['description']}")
        print(f"    可用: {provider['available']}")
        for model_type, model_info in provider['models'].items():
            print(f"    {model_type}: {model_info['model_name']} (启用: {model_info['enabled']})")
    
    # 列出当前提供商的模型
    print("\n2. 当前提供商模型:")
    models = manager.list_models()
    for model in models:
        print(f"  - {model['type']}: {model['model_name']}")
        print(f"    URL: {model['url']}")
        print(f"    启用: {model['enabled']}")
    
    # 获取当前提供商名称
    current_provider = manager.get_current_provider_name()
    print(f"\n3. 当前提供商: {current_provider}")
    
    # 切换提供商
    print("\n4. 切换提供商示例:")
    if manager.switch_provider("public"):
        print("  已切换到公网提供商")
    else:
        print("  切换失败，公网提供商不可用")


async def example_text_client():
    """文本客户端示例"""
    print("\n=== 文本客户端示例 ===")
    
    # 创建文本客户端
    client = TextClient()
    
    # 检查是否可用
    if not client.is_available():
        print("文本模型不可用")
        return
    
    print(f"模型名称: {client.get_model_name()}")
    print(f"模型URL: {client.get_url()}")
    
    # 调用聊天接口
    print("\n调用聊天接口:")
    response = await client.chat("你好，请介绍一下自己")
    print(f"回复: {response}")


async def example_embedding_client():
    """向量客户端示例"""
    print("\n=== 向量客户端示例 ===")
    
    # 创建向量客户端
    client = EmbeddingClient()
    
    # 检查是否可用
    if not client.is_available():
        print("向量模型不可用")
        return
    
    print(f"模型名称: {client.get_model_name()}")
    print(f"模型URL: {client.get_url()}")
    
    # 获取文本向量
    print("\n获取文本向量:")
    text = "Hello, world!"
    embedding = await client.embed(text)
    if embedding:
        print(f"文本: {text}")
        print(f"向量维度: {len(embedding)}")
        print(f"向量前5维: {embedding[:5]}")
    else:
        print("获取向量失败")


async def example_multimodal_client():
    """多模态客户端示例"""
    print("\n=== 多模态客户端示例 ===")
    
    # 创建多模态客户端
    client = MultimodalClient()
    
    # 检查是否可用
    if not client.is_available():
        print("多模态模型不可用，将回退到文本模型")
    
    print(f"模型名称: {client.get_model_name()}")
    print(f"模型URL: {client.get_url()}")


async def example_provider_switching():
    """提供商切换示例"""
    print("\n=== 提供商切换示例 ===")
    
    manager = get_model_manager()
    
    # 列出所有提供商
    providers = manager.list_providers()
    
    for provider in providers:
        provider_name = provider['name']
        print(f"\n尝试切换到: {provider_name}")
        
        if manager.switch_provider(provider_name):
            print(f"  成功切换到: {provider_name}")
            
            # 获取当前提供商的模型
            models = manager.list_models()
            for model in models:
                print(f"    {model['type']}: {model['model_name']} (启用: {model['enabled']})")
        else:
            print(f"  切换失败: {provider_name}")


async def main():
    """主函数"""
    print("AgentFlow AI模型管理示例")
    print("=" * 50)
    
    await example_model_manager()
    await example_text_client()
    await example_embedding_client()
    await example_multimodal_client()
    await example_provider_switching()
    
    print("\n" + "=" * 50)
    print("示例完成！")


if __name__ == "__main__":
    asyncio.run(main())
