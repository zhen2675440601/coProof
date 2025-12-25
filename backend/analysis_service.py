from typing import List, Dict, Any
import json
import re
from models import ModelConfig, ErrorType, ErrorDetail, PageAnalysis
from llm_adapter import LLMAdapterFactory
from text_processor import TextProcessor


class AnalysisService:
    def __init__(self):
        self.text_processor = TextProcessor()
    
    async def analyze_page(self, page_content: str, page_number: int, model_config: ModelConfig) -> PageAnalysis:
        adapter = LLMAdapterFactory.get_adapter(model_config.provider)
        
        grammar_errors = await self._analyze_grammar(page_content, page_number, adapter, model_config)
        punctuation_errors = await self._analyze_punctuation(page_content, page_number, adapter, model_config)
        typo_errors = await self._analyze_typos(page_content, page_number, adapter, model_config)
        paragraph_errors = await self._analyze_paragraphs(page_content, page_number, adapter, model_config)
        
        all_errors = grammar_errors + punctuation_errors + typo_errors + paragraph_errors
        
        return PageAnalysis(
            page_number=page_number,
            content=page_content,
            errors=all_errors
        )
    
    async def _analyze_grammar(self, text: str, page_number: int, adapter, model_config: ModelConfig) -> List[ErrorDetail]:
        prompt = self._get_grammar_prompt(text)
        messages = [{"role": "user", "content": prompt}]
        
        try:
            response = await adapter.chat(messages, model_config)
            return self._parse_errors(response, ErrorType.GRAMMAR, page_number, text)
        except Exception as e:
            print(f"Grammar analysis error: {e}")
            return []
    
    async def _analyze_punctuation(self, text: str, page_number: int, adapter, model_config: ModelConfig) -> List[ErrorDetail]:
        prompt = self._get_punctuation_prompt(text)
        messages = [{"role": "user", "content": prompt}]
        
        try:
            response = await adapter.chat(messages, model_config)
            return self._parse_errors(response, ErrorType.PUNCTUATION, page_number, text)
        except Exception as e:
            print(f"Punctuation analysis error: {e}")
            return []
    
    async def _analyze_typos(self, text: str, page_number: int, adapter, model_config: ModelConfig) -> List[ErrorDetail]:
        prompt = self._get_typo_prompt(text)
        messages = [{"role": "user", "content": prompt}]
        
        try:
            response = await adapter.chat(messages, model_config)
            return self._parse_errors(response, ErrorType.TYPO, page_number, text)
        except Exception as e:
            print(f"Typo analysis error: {e}")
            return []
    
    async def _analyze_paragraphs(self, text: str, page_number: int, adapter, model_config: ModelConfig) -> List[ErrorDetail]:
        prompt = self._get_paragraph_prompt(text)
        messages = [{"role": "user", "content": prompt}]
        
        try:
            response = await adapter.chat(messages, model_config)
            return self._parse_errors(response, ErrorType.PARAGRAPH, page_number, text)
        except Exception as e:
            print(f"Paragraph analysis error: {e}")
            return []
    
    def _get_grammar_prompt(self, text: str) -> str:
        return f"""请分析以下中文文本的语法错误，包括主谓宾搭配不当、语序错误、成分残缺等问题。

文本内容：
{text}

请以JSON格式返回分析结果，格式如下：
{{
    "errors": [
        {{
            "position": 字符位置（从0开始）,
            "length": 错误文本长度,
            "original_text": "错误原文",
            "suggestion": "修改建议",
            "reason": "修改理由"
        }}
    ]
}}

如果没有发现语法错误，返回 {{"errors": []}}。"""
    
    def _get_punctuation_prompt(self, text: str) -> str:
        return f"""请分析以下中文文本的标点符号使用情况，包括逗号滥用、句号缺失、引号使用不当等问题。

文本内容：
{text}

请以JSON格式返回分析结果，格式如下：
{{
    "errors": [
        {{
            "position": 字符位置（从0开始）,
            "length": 错误文本长度,
            "original_text": "错误原文",
            "suggestion": "修改建议",
            "reason": "修改理由"
        }}
    ]
}}

如果没有发现标点错误，返回 {{"errors": []}}。"""
    
    def _get_typo_prompt(self, text: str) -> str:
        return f"""请分析以下中文文本的错别字，包括同音字、形近字错误（如"在"vs"再"、"做"vs"作"）。

文本内容：
{text}

请以JSON格式返回分析结果，格式如下：
{{
    "errors": [
        {{
            "position": 字符位置（从0开始）,
            "length": 错误文本长度,
            "original_text": "错误原文",
            "suggestion": "修改建议",
            "reason": "修改理由"
        }}
    ]
}}

如果没有发现错别字，返回 {{"errors": []}}。"""
    
    def _get_paragraph_prompt(self, text: str) -> str:
        return f"""请分析以下中文文本的段落结构，提出逻辑衔接优化建议。

文本内容：
{text}

请以JSON格式返回分析结果，格式如下：
{{
    "errors": [
        {{
            "position": 段落起始位置（从0开始）,
            "length": 段落长度,
            "original_text": "原文段落",
            "suggestion": "优化建议",
            "reason": "优化理由"
        }}
    ]
}}

如果没有需要优化的段落，返回 {{"errors": []}}。"""
    
    def _parse_errors(self, response: str, error_type: ErrorType, page_number: int, text: str) -> List[ErrorDetail]:
        try:
            json_match = re.search(r'\{[\s\S]*\}', response)
            if not json_match:
                return []
            
            data = json.loads(json_match.group())
            errors = data.get("errors", [])
            
            result = []
            for error in errors:
                position = error.get("position", 0)
                length = error.get("length", 0)
                
                if position + length <= len(text):
                    result.append(ErrorDetail(
                        error_type=error_type,
                        position=position,
                        length=length,
                        original_text=error.get("original_text", ""),
                        suggestion=error.get("suggestion", ""),
                        reason=error.get("reason", ""),
                        page_number=page_number
                    ))
            
            return result
        except Exception as e:
            print(f"Parse errors error: {e}")
            return []
    
    def calculate_statistics(self, pages: List[PageAnalysis]) -> Dict[str, int]:
        stats = {
            "grammar": 0,
            "punctuation": 0,
            "typo": 0,
            "paragraph": 0,
            "total": 0
        }
        
        for page in pages:
            for error in page.errors:
                stats[error.error_type.value] += 1
                stats["total"] += 1
        
        return stats
    
    def generate_suggestions(self, pages: List[PageAnalysis]) -> List[str]:
        suggestions = []
        
        for page in pages:
            for error in page.errors:
                suggestion = f"第{page.page_number}页：{error.original_text} → {error.suggestion}（{error.reason}）"
                suggestions.append(suggestion)
        
        return suggestions
