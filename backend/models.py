from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class ChatMessage(BaseModel):
    """Represents a chat message in the conversation history"""
    role: str = Field(..., description="Role of the message sender (user or assistant)")
    content: str = Field(..., description="Content of the message")


class ExecuteRequest(BaseModel):
    """Request model for simple code execution without AI analysis"""
    code: str = Field(..., description="The user's code to execute")
    language: str = Field(
        ..., 
        description="Programming language (e.g., 'python', 'javascript', 'cpp')"
    )


class AnalyzeRequest(BaseModel):
    """Request model for code analysis"""
    question: str = Field(..., description="The coding question or problem statement")
    code: str = Field(..., description="The user's code solution")
    
    language: str = Field(
        ..., 
        description="Programming language of the submission (e.g., 'python', 'javascript', 'cpp')"
    )
    
    previously_highlighted: List[int] = Field(
        default_factory=list,
        description="Line numbers that have been previously highlighted"
    )
    chat_history: List[ChatMessage] = Field(
        default_factory=list,
        description="Previous conversation history"
    )

# models.py
# from pydantic import BaseModel, Field
# from typing import List, Optional, Dict, Any

# ... ChatMessage, ExecuteRequest, AnalyzeRequest remain the same ...

# 1. NEW: Model specifically for the AI to fill out
class AIAnalysisResponse(BaseModel):
    """Output schema strictly for the LLM generation"""
    lines_to_highlight: List[int] = Field(
        ...,
        description="Line numbers to highlight in the code (1-indexed)"
    )
    message: str = Field(
        ...,
        description="Socratic hint, question, or feedback for the user"
    )
    is_correct: bool = Field(
        ...,
        description="Whether the code is correct and complete"
    )
    encouragement: Optional[str] = Field(
        None,
        description="Positive encouragement message when code is correct"
    )

# 2. UPDATED: The Full Response that extends the AI response
class AnalyzeResponse(AIAnalysisResponse):
    """Final response sent to the frontend, combining AI + Engineering data"""
    # These fields are HIDDEN from the LLM
    execution_output: Optional[str] = None
    complexity_analysis: Optional[Dict[str, Any]] = None