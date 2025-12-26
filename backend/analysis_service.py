from typing import List, Dict, Any
import json
import re
from models import ModelConfig, ErrorType, ErrorDetail, PageAnalysis, ModelProvider
from llm_adapter import LLMAdapterFactory
from text_processor import TextProcessor


class AnalysisService:
    def __init__(self):
        self.text_processor = TextProcessor()
    
    async def analyze_page(self, page_content: str, page_number: int, model_config: Any) -> PageAnalysis:
        # 确保model_config是ModelConfig对象，如果不是则尝试从字典创建
        if not isinstance(model_config, ModelConfig):
            # 如果model_config是字典，则转换为ModelConfig对象
            if isinstance(model_config, dict):
                provider_value = model_config.get('provider')
                # 确保provider不是None
                if provider_value is None:
                    raise ValueError("provider field cannot be None")
                
                # 转换provider为ModelProvider枚举
                if isinstance(provider_value, str):
                    provider = ModelProvider(provider_value)
                else:
                    provider = provider_value
                
                model_config = ModelConfig(
                    provider=provider,
                    model_name=model_config.get('model_name'),
                    api_key=model_config.get('api_key'),
                    base_url=model_config.get('base_url'),
                    parameters=model_config.get('parameters')
                )
            else:
                raise ValueError(f"Expected ModelConfig object or dict, got {type(model_config)}")
        
        provider = model_config.provider
        if isinstance(provider, str):
            provider = ModelProvider(provider)
            
        # 再次检查并注入API Key（作为双重保险，或者处理直接调用Service的情况）
        if not model_config.api_key:
            if provider == ModelProvider.OPENAI:
                model_config.api_key = settings.openai_api_key
                if not model_config.base_url:
                    model_config.base_url = settings.openai_base_url
            elif provider == ModelProvider.ANTHROPIC:
                model_config.api_key = settings.anthropic_api_key
            elif provider == ModelProvider.ZHIPUAI:
                model_config.api_key = settings.zhipuai_api_key
            elif provider == ModelProvider.DASHSCOPE:
                model_config.api_key = settings.dashscope_api_key
        
        # 调试日志：确认最终使用的配置
        print(f"DEBUG: Analysis using provider={provider}, model={model_config.model_name}")
        print(f"DEBUG: API Key present: {bool(model_config.api_key)}")
        if model_config.api_key:
            print(f"DEBUG: API Key prefix: {model_config.api_key[:4]}***")
        
        adapter = LLMAdapterFactory.get_adapter(provider)
        
        # 确保model_config传递给其他方法时也是正确的类型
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
        # 确保在调用适配器时model_config也是正确的类型
        if not isinstance(model_config, ModelConfig):
            if isinstance(model_config, dict):
                provider_value = model_config.get('provider')
                if provider_value is None:
                    raise ValueError("provider field cannot be None")
                
                if isinstance(provider_value, str):
                    provider = ModelProvider(provider_value)
                else:
                    provider = provider_value
                
                model_config = ModelConfig(
                    provider=provider,
                    model_name=model_config.get('model_name'),
                    api_key=model_config.get('api_key'),
                    base_url=model_config.get('base_url'),
                    parameters=model_config.get('parameters')
                )
            else:
                raise ValueError(f"Expected ModelConfig object or dict, got {type(model_config)}")
        
        prompt = self._get_grammar_prompt(text)
        messages = [{"role": "user", "content": prompt}]
        
        try:
            response = await adapter.chat(messages, model_config)
            return self._parse_errors(response, ErrorType.GRAMMAR, page_number, text)
        except Exception as e:
            print(f"Grammar analysis error: {e}")
            return []

    async def _analyze_punctuation(self, text: str, page_number: int, adapter, model_config: ModelConfig) -> List[ErrorDetail]:
        if not isinstance(model_config, ModelConfig):
            if isinstance(model_config, dict):
                provider_value = model_config.get('provider')
                if provider_value is None:
                    raise ValueError("provider field cannot be None")
                
                if isinstance(provider_value, str):
                    provider = ModelProvider(provider_value)
                else:
                    provider = provider_value
                
                model_config = ModelConfig(
                    provider=provider,
                    model_name=model_config.get('model_name'),
                    api_key=model_config.get('api_key'),
                    base_url=model_config.get('base_url'),
                    parameters=model_config.get('parameters')
                )
            else:
                raise ValueError(f"Expected ModelConfig object or dict, got {type(model_config)}")
        
        prompt = self._get_punctuation_prompt(text)
        messages = [{"role": "user", "content": prompt}]
        
        try:
            response = await adapter.chat(messages, model_config)
            return self._parse_errors(response, ErrorType.PUNCTUATION, page_number, text)
        except Exception as e:
            print(f"Punctuation analysis error: {e}")
            return []

    async def _analyze_typos(self, text: str, page_number: int, adapter, model_config: ModelConfig) -> List[ErrorDetail]:
        if not isinstance(model_config, ModelConfig):
            if isinstance(model_config, dict):
                provider_value = model_config.get('provider')
                if provider_value is None:
                    raise ValueError("provider field cannot be None")
                
                if isinstance(provider_value, str):
                    provider = ModelProvider(provider_value)
                else:
                    provider = provider_value
                
                model_config = ModelConfig(
                    provider=provider,
                    model_name=model_config.get('model_name'),
                    api_key=model_config.get('api_key'),
                    base_url=model_config.get('base_url'),
                    parameters=model_config.get('parameters')
                )
            else:
                raise ValueError(f"Expected ModelConfig object or dict, got {type(model_config)}")
        
        prompt = self._get_typo_prompt(text)
        messages = [{"role": "user", "content": prompt}]
        
        try:
            response = await adapter.chat(messages, model_config)
            return self._parse_errors(response, ErrorType.TYPO, page_number, text)
        except Exception as e:
            print(f"Typo analysis error: {e}")
            return []

    async def _analyze_paragraphs(self, text: str, page_number: int, adapter, model_config: ModelConfig) -> List[ErrorDetail]:
        if not isinstance(model_config, ModelConfig):
            if isinstance(model_config, dict):
                provider_value = model_config.get('provider')
                if provider_value is None:
                    raise ValueError("provider field cannot be None")
                
                if isinstance(provider_value, str):
                    provider = ModelProvider(provider_value)
                else:
                    provider = provider_value
                
                model_config = ModelConfig(
                    provider=provider,
                    model_name=model_config.get('model_name'),
                    api_key=model_config.get('api_key'),
                    base_url=model_config.get('base_url'),
                    parameters=model_config.get('parameters')
                )
            else:
                raise ValueError(f"Expected ModelConfig object or dict, got {type(model_config)}")
        
        prompt = self._get_paragraph_prompt(text)
        messages = [{"role": "user", "content": prompt}]
        
        try:
            response = await adapter.chat(messages, model_config)
            return self._parse_errors(response, ErrorType.PARAGRAPH, page_number, text)
        except Exception as e:
            print(f"Paragraph analysis error: {e}")
            return []

    def _get_grammar_prompt(self, text: str) -> str:
        return f"""你是一位拥有15年经验的中文语法专家，专注于现代汉语语法分析。请根据《现代汉语语法》(商务印书馆)标准，分析以下文章中的语法错误，特别关注主谓宾搭配、语序、成分残缺等问题。

文本内容：
{text}

请务必直接返回JSON格式结果，不要包含 markdown 格式标记（如 ```json ... ```），格式如下：
{{
    "errors": [
        {{
            "position": 错误起始位置（全文的字符偏移量，整数，从0开始）,
            "length": 错误文本长度（整数）,
            "original_text": "原错误文本",
            "suggestion": "修改建议",
            "reason": "错误原因及《现代汉语语法》相关依据"
        }}
    ]
}}
"""

    def _get_punctuation_prompt(self, text: str) -> str:
        return f"""请分析以下中文文本的标点符号使用问题，包括：

1. 逗号滥用或缺失
2. 句号、问号、感叹号使用不当
3. 引号使用错误
4. 其他标点符号问题

文本内容：
{text}

请以JSON格式返回分析结果，格式如下：
{{
    "errors": [
        {{
            "position": 错误起始位置（从0开始）,
            "length": 错误文本长度,
            "original_text": "原错误文本",
            "suggestion": "修改建议",
            "reason": "错误原因"
        }}
    ]
}}
"""

    def _get_typo_prompt(self, text: str) -> str:
        return f"""你是一位汉字识别专家，精通同音字、形近字辨析，熟悉《现代汉语词典》(第7版)。请分析以下文章中的错别字和同音字错误，特别关注"在/再"、"做/作"、"的/地/得"等常见混淆。

文本内容：
{text}

请务必直接返回JSON格式结果，不要包含 markdown 格式标记（如 ```json ... ```），格式如下：
{{
    "errors": [
        {{
            "position": 错误起始位置（全文的字符偏移量，整数，从0开始）,
            "length": 错误文本长度（整数）,
            "original_text": "原错误文本",
            "suggestion": "修改建议",
            "reason": "错误原因及《现代汉语词典》辨析"
        }}
    ]
}}
"""

    def _get_paragraph_prompt(self, text: str) -> str:
        return f"""你是一位文章结构设计师，专注于段落逻辑和衔接优化。请分析以下文章的段落结构，提出优化建议，特别关注段落间的逻辑衔接、信息密度和主题一致性。

文本内容：
{text}

请务必直接返回JSON格式结果，不要包含 markdown 格式标记（如 ```json ... ```），格式如下：
{{
    "errors": [
        {{
            "position": 段落起始位置（全文的字符偏移量，整数，从0开始）,
            "length": 段落长度（整数）,
            "original_text": "原文段落",
            "suggestion": "优化建议",
            "reason": "优化理由"
        }}
    ]
}}
"""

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