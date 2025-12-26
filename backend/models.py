from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from enum import Enum


class ModelProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    ZHIPUAI = "zhipuai"
    QIANFAN = "qianfan"
    DASHSCOPE = "dashscope"
    OLLAMA = "ollama"


class ModelConfig(BaseModel):
    model_config = ConfigDict(
        protected_namespaces=()
    )
    provider: ModelProvider
    model_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None


class InputMethod(str, Enum):
    TEXT = "text"
    FILE = "file"


class ErrorType(str, Enum):
    GRAMMAR = "grammar"
    PUNCTUATION = "punctuation"
    TYPO = "typo"
    PARAGRAPH = "paragraph"


class ErrorDetail(BaseModel):
    error_type: ErrorType
    position: int
    length: int
    original_text: str
    suggestion: str
    reason: str
    page_number: int


class PageAnalysis(BaseModel):
    page_number: int
    content: str
    errors: List[ErrorDetail]


class AnalysisResult(BaseModel):
    total_pages: int
    pages: List[PageAnalysis]
    error_statistics: Dict[str, int]
    suggestions: List[str]


class TextAnalysisRequest(BaseModel):
    input_method: InputMethod
    text: Optional[str] = None
    model: ModelConfig


class FileAnalysisRequest(BaseModel):
    model: ModelConfig


class AnalysisResponse(BaseModel):
    success: bool
    message: str
    data: Optional[AnalysisResult] = None