"""审核Agent"""

from typing import List, Dict, Any, Optional
from .base_agent import BaseAgent


class ReviewerAgent(BaseAgent):
    """审核Agent"""
    
    def __init__(self, agent_id: str, name: str, **kwargs):
        super().__init__(agent_id, name, **kwargs)
        self.reviews = {}
    
    def review_content(self, content_id: str, content: str, content_type: str = "text") -> Dict[str, Any]:
        """审核内容"""
        review_result = {
            "content_id": content_id,
            "content_type": content_type,
            "status": "pending",
            "issues": [],
            "suggestions": [],
            "score": 0,
        }
        
        # 执行审核逻辑
        issues, suggestions, score = self._analyze_content(content, content_type)
        
        review_result["issues"] = issues
        review_result["suggestions"] = suggestions
        review_result["score"] = score
        review_result["status"] = "completed"
        
        self.reviews[content_id] = review_result
        return review_result
    
    def _analyze_content(self, content: str, content_type: str) -> tuple:
        """分析内容"""
        issues = []
        suggestions = []
        score = 100
        
        # 检查内容长度
        if len(content) < 10:
            issues.append("内容过短")
            score -= 20
        
        # 检查敏感词
        sensitive_words = ["敏感词1", "敏感词2"]
        for word in sensitive_words:
            if word in content:
                issues.append(f"包含敏感词: {word}")
                score -= 30
        
        # 检查格式
        if content_type == "code":
            if not content.strip().startswith(("def ", "class ", "import ")):
                suggestions.append("代码格式不规范")
                score -= 10
        
        return issues, suggestions, max(0, score)
    
    def get_review(self, content_id: str) -> Optional[Dict[str, Any]]:
        """获取审核结果"""
        return self.reviews.get(content_id)
    
    def list_reviews(self) -> List[Dict[str, Any]]:
        """列出所有审核结果"""
        return list(self.reviews.values())
    
    def approve_content(self, content_id: str) -> bool:
        """批准内容"""
        if content_id in self.reviews:
            self.reviews[content_id]["status"] = "approved"
            return True
        return False
    
    def reject_content(self, content_id: str, reason: str = "") -> bool:
        """拒绝内容"""
        if content_id in self.reviews:
            self.reviews[content_id]["status"] = "rejected"
            self.reviews[content_id]["rejection_reason"] = reason
            return True
        return False
