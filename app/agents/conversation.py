"""对话式协作系统 (借鉴AutoGen)"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
import time


@dataclass
class Message:
    """消息"""
    sender: str         # 发送者
    receiver: str       # 接收者
    content: str        # 内容
    timestamp: float = field(default_factory=time.time)
    message_type: str = "text"  # 消息类型
    metadata: Dict[str, Any] = field(default_factory=dict)


class ConversationAgent:
    """对话式Agent (借鉴AutoGen)
    
    特点：
    1. 对话式交互
    2. 消息历史
    3. 代码执行
    4. 人机协作
    """
    
    def __init__(
        self,
        name: str,
        system_message: str = "",
        llm: Any = None,
        human_input_mode: str = "NEVER",  # NEVER, TERMINATE, ALWAYS
        max_consecutive_auto_reply: int = 10,
        code_execution_config: Dict[str, Any] = None,
        **kwargs,
    ):
        self.name = name
        self.system_message = system_message
        self.llm = llm
        self.human_input_mode = human_input_mode
        self.max_consecutive_auto_reply = max_consecutive_auto_reply
        self.code_execution_config = code_execution_config or {}
        
        # 消息历史
        self.messages: List[Message] = []
        
        # 对话状态
        self.is_active = True
        self.consecutive_auto_reply = 0
    
    def receive(self, message: Message) -> Optional[str]:
        """接收消息"""
        self.messages.append(message)
        
        # 检查是否需要人工输入
        if self.human_input_mode == "ALWAYS":
            return self._get_human_input(message)
        
        # 自动生成回复
        reply = self._generate_reply(message)
        
        # 检查连续自动回复次数
        self.consecutive_auto_reply += 1
        if self.consecutive_auto_reply >= self.max_consecutive_auto_reply:
            self.is_active = False
            return "达到最大连续回复次数，停止对话。"
        
        return reply
    
    def send(self, receiver: 'ConversationAgent', content: str) -> Optional[str]:
        """发送消息"""
        message = Message(
            sender=self.name,
            receiver=receiver.name,
            content=content,
        )
        
        self.messages.append(message)
        return receiver.receive(message)
    
    def _generate_reply(self, message: Message) -> str:
        """生成回复"""
        if self.llm:
            # 构建提示
            prompt = self._build_prompt(message)
            return self._call_llm(prompt)
        
        # 默认回复
        return f"[{self.name}] 已收到消息: {message.content[:50]}..."
    
    def _build_prompt(self, message: Message) -> str:
        """构建提示"""
        prompt = f"""你是一个名为 {self.name} 的AI助手。

系统消息: {self.system_message}

对话历史:
"""
        # 添加最近的消息
        for msg in self.messages[-10:]:
            prompt += f"{msg.sender}: {msg.content}\n"
        
        prompt += f"\n{message.sender}: {message.content}\n"
        prompt += f"\n{self.name}: "
        
        return prompt
    
    def _call_llm(self, prompt: str) -> str:
        """调用LLM"""
        # 这里可以集成不同的LLM
        return f"[{self.name}] 已处理消息"
    
    def _get_human_input(self, message: Message) -> str:
        """获取人工输入"""
        # 在实际应用中，这里会等待用户输入
        return f"[{self.name}] 等待人工输入..."
    
    def initiate_chat(
        self,
        receiver: 'ConversationAgent',
        message: str,
        max_turns: int = 10,
    ) -> List[Message]:
        """发起对话"""
        conversation = []
        
        # 发送初始消息
        current_message = Message(
            sender=self.name,
            receiver=receiver.name,
            content=message,
        )
        conversation.append(current_message)
        
        # 对话循环
        for turn in range(max_turns):
            # 接收方回复
            reply = receiver.receive(current_message)
            
            if not reply or not receiver.is_active:
                break
            
            reply_message = Message(
                sender=receiver.name,
                receiver=self.name,
                content=reply,
            )
            conversation.append(reply_message)
            
            # 发送方回复
            if self.human_input_mode == "TERMINATE" and "terminate" in reply.lower():
                break
            
            my_reply = self.receive(reply_message)
            
            if not my_reply or not self.is_active:
                break
            
            my_message = Message(
                sender=self.name,
                receiver=receiver.name,
                content=my_reply,
            )
            conversation.append(my_message)
        
        return conversation
    
    def get_messages(self) -> List[Dict[str, Any]]:
        """获取消息历史"""
        return [
            {
                "sender": msg.sender,
                "receiver": msg.receiver,
                "content": msg.content,
                "timestamp": msg.timestamp,
            }
            for msg in self.messages
        ]


class UserProxyAgent(ConversationAgent):
    """用户代理Agent (借鉴AutoGen)
    
    代表用户参与对话
    """
    
    def __init__(
        self,
        name: str = "user_proxy",
        human_input_mode: str = "TERMINATE",
        code_execution_config: Dict[str, Any] = None,
        **kwargs,
    ):
        super().__init__(
            name=name,
            system_message="你代表用户参与对话。在需要时获取用户输入。",
            human_input_mode=human_input_mode,
            code_execution_config=code_execution_config,
            **kwargs,
        )
    
    def _generate_reply(self, message: Message) -> str:
        """生成回复"""
        # 检查是否需要终止
        if self._should_terminate(message):
            return "TERMINATE"
        
        # 传递给用户
        if self.human_input_mode in ["ALWAYS", "TERMINATE"]:
            return self._get_human_input(message)
        
        return super()._generate_reply(message)
    
    def _should_terminate(self, message: Message) -> bool:
        """检查是否应该终止"""
        terminate_keywords = ["terminate", "end", "stop", "结束", "停止"]
        return any(keyword in message.content.lower() for keyword in terminate_keywords)


class GroupChat:
    """群聊 (借鉴AutoGen)
    
    多Agent群聊协作
    """
    
    def __init__(
        self,
        agents: List[ConversationAgent],
        messages: List[Message] = None,
        max_round: int = 10,
        speaker_selection_method: str = "auto",  # auto, round_robin, random
    ):
        self.agents = agents
        self.messages = messages or []
        self.max_round = max_round
        self.speaker_selection_method = speaker_selection_method
    
    def select_speaker(self, last_speaker: ConversationAgent) -> ConversationAgent:
        """选择下一个发言者"""
        if self.speaker_selection_method == "round_robin":
            # 轮询
            idx = self.agents.index(last_speaker)
            return self.agents[(idx + 1) % len(self.agents)]
        
        elif self.speaker_selection_method == "random":
            # 随机
            import random
            return random.choice(self.agents)
        
        else:  # auto
            # 自动选择（简单实现）
            for agent in self.agents:
                if agent != last_speaker and agent.is_active:
                    return agent
            return self.agents[0]
    
    def chat(self, initial_message: str, initiator: ConversationAgent = None) -> List[Message]:
        """开始群聊"""
        if not initiator:
            initiator = self.agents[0]
        
        # 发送初始消息
        current_message = Message(
            sender=initiator.name,
            receiver="group",
            content=initial_message,
        )
        self.messages.append(current_message)
        
        # 群聊循环
        current_speaker = initiator
        for round_num in range(self.max_round):
            # 选择下一个发言者
            next_speaker = self.select_speaker(current_speaker)
            
            # 发言
            reply = next_speaker.receive(current_message)
            
            if not reply or not next_speaker.is_active:
                break
            
            reply_message = Message(
                sender=next_speaker.name,
                receiver="group",
                content=reply,
            )
            self.messages.append(reply_message)
            
            current_speaker = next_speaker
            current_message = reply_message
        
        return self.messages
