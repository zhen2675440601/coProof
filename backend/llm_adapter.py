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
    
    def _get_client(self, api_key: Optional[str]):
        try:
            from openai import AsyncOpenAI
            return AsyncOpenAI(api_key=api_key)
        except ImportError:
            return None
    
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        client = self._get_client(model_config.api_key)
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
        
        response = await client.chat.completions.create(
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
            import qianfan
            return qianfan.ChatCompletion(ak=access_key, sk=secret_key)
        except ImportError:
            return None
    
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        client = self._get_client(model_config.api_key, model_config.base_url)
        if not client:
            raise Exception("Qianfan client not available")
        
        response = await client.achat(
            model=model_config.model_name,
            messages=messages
        )
        return response.body["result"]
    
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
    
    def _get_client(self, base_url: Optional[str] = None):
        try:
            from openai import AsyncOpenAI
            base_url = base_url or "http://localhost:11434/v1"
            return AsyncOpenAI(base_url=base_url, api_key="ollama")
        except ImportError:
            return None
    
    async def chat(self, messages: list, model_config: ModelConfig) -> str:
        client = self._get_client(model_config.base_url)
        if not client:
            raise Exception("Ollama client not available")
        
        response = await client.chat.completions.create(
            model=model_config.model_name,
            messages=messages,
            **(model_config.parameters or {})
        )
        return response.choices[0].message.content
    
    def is_configured(self, model_config: ModelConfig) -> bool:
        return True  # Ollama doesn't require authentication


class LLMAdapterFactory:
    @staticmethod
    def get_adapter(provider):
        # 确保provider是ModelProvider枚举类型
        if isinstance(provider, str):
            provider = ModelProvider(provider)
        
        if provider == ModelProvider.OPENAI:
            return OpenAIAdapter()
        elif provider == ModelProvider.ANTHROPIC:
            return AnthropicAdapter()
        elif provider == ModelProvider.ZHIPUAI:
            return ZhipuAIAdapter()
        elif provider == ModelProvider.QIANFAN:
            return QianfanAdapter()
        elif provider == ModelProvider.DASHSCOPE:
            return DashscopeAdapter()
        elif provider == ModelProvider.OLLAMA:
            return OllamaAdapter()
        else:
            raise ValueError(f"Unsupported provider: {provider}")


# 为兼容性添加一些常量
PROVIDER_ADAPTERS = {
    ModelProvider.OPENAI: OpenAIAdapter,
    ModelProvider.ANTHROPIC: AnthropicAdapter,
    ModelProvider.ZHIPUAI: ZhipuAIAdapter,
    ModelProvider.QIANFAN: QianfanAdapter,
    ModelProvider.DASHSCOPE: DashscopeAdapter,
    ModelProvider.OLLAMA: OllamaAdapter
}