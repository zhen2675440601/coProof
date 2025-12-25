from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from models import ModelConfig, ModelProvider


class LLMAdapter(ABC):
    @abstractmethod
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        pass
    
    @abstractmethod
    def is_configured(self, model_config: ModelConfig) -> bool:
        pass


class OpenAIAdapter(LLMAdapter):
    def __init__(self):
        self.client = None
    
    def _get_client(self, api_key: Optional[str], base_url: Optional[str]):
        try:
            from openai import AsyncOpenAI
            return AsyncOpenAI(api_key=api_key, base_url=base_url)
        except ImportError:
            return None
    
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        client = self._get_client(model_config.api_key, model_config.base_url)
        if not client:
            raise Exception("OpenAI client not available")
        
        response = await client.chat.completions.create(
            model=model_config.model_name,
            messages=messages,
            **(model_config.parameters or {})
        )
        return response.choices[0].message.content
    
    def is_configured(self, model_config: ModelConfig) -> bool:
        return bool(model_config.api_key)


class AnthropicAdapter(LLMAdapter):
    def __init__(self):
        self.client = None
    
    def _get_client(self, api_key: Optional[str]):
        try:
            from anthropic import AsyncAnthropic
            return AsyncAnthropic(api_key=api_key)
        except ImportError:
            return None
    
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        client = self._get_client(model_config.api_key)
        if not client:
            raise Exception("Anthropic client not available")
        
        response = await client.messages.create(
            model=model_config.model_name,
            max_tokens=4096,
            messages=messages
        )
        return response.content[0].text
    
    def is_configured(self, model_config: ModelConfig) -> bool:
        return bool(model_config.api_key)


class ZhipuAIAdapter(LLMAdapter):
    def __init__(self):
        self.client = None
    
    def _get_client(self, api_key: Optional[str]):
        try:
            from zhipuai import ZhipuAI
            return ZhipuAI(api_key=api_key)
        except ImportError:
            return None
    
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        client = self._get_client(model_config.api_key)
        if not client:
            raise Exception("ZhipuAI client not available")
        
        response = client.chat.completions.create(
            model=model_config.model_name,
            messages=messages,
            **(model_config.parameters or {})
        )
        return response.choices[0].message.content
    
    def is_configured(self, model_config: ModelConfig) -> bool:
        return bool(model_config.api_key)


class QianfanAdapter(LLMAdapter):
    def __init__(self):
        self.client = None
    
    def _get_client(self, access_key: Optional[str], secret_key: Optional[str]):
        try:
            from qianfan import ChatCompletion
            return ChatCompletion(ak=access_key, sk=secret_key)
        except ImportError:
            return None
    
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        client = self._get_client(model_config.api_key, model_config.base_url)
        if not client:
            raise Exception("Qianfan client not available")
        
        response = await client.do(
            model=model_config.model_name,
            messages=messages,
            **(model_config.parameters or {})
        )
        return response['result']
    
    def is_configured(self, model_config: ModelConfig) -> bool:
        return bool(model_config.api_key and model_config.base_url)


class DashscopeAdapter(LLMAdapter):
    def __init__(self):
        self.client = None
    
    def _get_client(self, api_key: Optional[str]):
        try:
            import dashscope
            return dashscope
        except ImportError:
            return None
    
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        dashscope = self._get_client(model_config.api_key)
        if not dashscope:
            raise Exception("Dashscope client not available")
        
        response = await dashscope.Generation.call(
            api_key=model_config.api_key,
            model=model_config.model_name,
            messages=messages,
            result_format='message',
            **(model_config.parameters or {})
        )
        return response['output']['choices'][0]['message']['content']
    
    def is_configured(self, model_config: ModelConfig) -> bool:
        return bool(model_config.api_key)


class OllamaAdapter(LLMAdapter):
    def __init__(self):
        self.client = None
    
    def _get_client(self, base_url: str):
        try:
            from ollama import AsyncClient
            return AsyncClient(host=base_url)
        except ImportError:
            return None
    
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        client = self._get_client(model_config.base_url or "http://localhost:11434")
        if not client:
            raise Exception("Ollama client not available")
        
        response = await client.chat(
            model=model_config.model_name,
            messages=messages,
            **(model_config.parameters or {})
        )
        return response['message']['content']
    
    def is_configured(self, model_config: ModelConfig) -> bool:
        return True


class LLMAdapterFactory:
    _adapters: Dict[ModelProvider, LLMAdapter] = {
        ModelProvider.OPENAI: OpenAIAdapter(),
        ModelProvider.ANTHROPIC: AnthropicAdapter(),
        ModelProvider.ZHIPUAI: ZhipuAIAdapter(),
        ModelProvider.QIANFAN: QianfanAdapter(),
        ModelProvider.DASHSCOPE: DashscopeAdapter(),
        ModelProvider.OLLAMA: OllamaAdapter(),
    }
    
    @classmethod
    def get_adapter(cls, provider: ModelProvider) -> LLMAdapter:
        return cls._adapters.get(provider)
    
    @classmethod
    def register_adapter(cls, provider: ModelProvider, adapter: LLMAdapter):
        cls._adapters[provider] = adapter
