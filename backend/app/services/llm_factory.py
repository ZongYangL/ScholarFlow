"""
LLM工厂类 - 支持多种大语言模型
"""
import logging
import os
from enum import Enum

from langchain_core.language_models import BaseLanguageModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class LLMProvider(Enum):
    """LLM提供商枚举"""
    OPENAI = "openai"
    GEMINI = "gemini"


class LLMFactory:
    """LLM工厂类，负责创建和配置不同的语言模型"""

    # 支持的模型配置
    OPENAI_MODELS = {
        "gpt-3.5-turbo": {"max_tokens": 4096, "temperature": 0.1},
        "gpt-4": {"max_tokens": 8192, "temperature": 0.1},
        "gpt-4-turbo": {"max_tokens": 128000, "temperature": 0.1},
        "gpt-4o": {"max_tokens": 128000, "temperature": 0.1},
        "gpt-5.2": {"max_tokens": 128000, "temperature": 0.1},
        "gpt-5.2-chat": {"max_tokens": 128000, "temperature": 0.1},
        "gpt-5.2-reasoning": {"max_tokens": 128000, "temperature": 0.1},
    }

    GEMINI_MODELS = {
        "gemini-pro": {"max_tokens": 32768, "temperature": 0.1},
        "gemini-pro-vision": {"max_tokens": 16384, "temperature": 0.1},
        "gemini-1.5-pro": {"max_tokens": 2097152, "temperature": 0.1},
        "gemini-1.5-flash": {"max_tokens": 1048576, "temperature": 0.1},
    }

    @classmethod
    def create_llm(cls, model_name: str, **kwargs) -> BaseLanguageModel:
        """
        根据模型名称创建对应的LLM实例

        Args:
            model_name: 模型名称，如 "gpt-3.5-turbo", "gemini-pro" 等
            **kwargs: 额外的模型参数

        Returns:
            BaseLanguageModel: LLM实例

        Raises:
            ValueError: 不支持的模型
            ValueError: 缺少必需的API密钥
        """
        try:
            # OpenAI 模型
            if model_name.startswith("gpt"):
                return cls._create_openai_llm(model_name, **kwargs)

            # Gemini 模型
            elif model_name.startswith("gemini"):
                return cls._create_gemini_llm(model_name, **kwargs)

            else:
                raise ValueError(f"不支持的模型: {model_name}")

        except Exception as e:
            logger.error(f"创建LLM失败: {str(e)}")
            raise

    @classmethod
    def _create_openai_llm(cls, model_name: str, **kwargs) -> ChatOpenAI:
        """创建OpenAI模型"""
        # 获取API密钥
        api_key = kwargs.get('api_key') or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("未设置OPENAI_API_KEY环境变量")

        # 获取模型配置
        model_config = cls.OPENAI_MODELS.get(model_name, {})

        # 合并参数，用户传入的参数优先级更高
        params = {
            "api_key": api_key,
            "model": model_name,
            "temperature": kwargs.get('temperature', model_config.get('temperature', 0.1)),
            "max_tokens": kwargs.get('max_tokens', model_config.get('max_tokens', 4096)),
        }

        # 添加其他用户参数
        params.update({k: v for k, v in kwargs.items()
                    if k not in ['api_key', 'temperature', 'max_tokens']})

        logger.info(f"创建OpenAI模型: {model_name}")
        return ChatOpenAI(**params)

    @classmethod
    def _create_gemini_llm(cls, model_name: str, **kwargs) -> ChatGoogleGenerativeAI:
        """创建Google Gemini模型"""
        # 获取API密钥
        api_key = kwargs.get('api_key') or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("未设置GOOGLE_API_KEY环境变量")

        # 获取模型配置
        model_config = cls.GEMINI_MODELS.get(model_name, {})

        # 合并参数
        params = {
            "api_key": api_key,
            "model": model_name,
            "temperature": kwargs.get('temperature', model_config.get('temperature', 0.1)),
            "max_tokens": kwargs.get('max_tokens', model_config.get('max_tokens', 32768)),
        }

        # 添加其他用户参数
        params.update({k: v for k, v in kwargs.items()
                    if k not in ['api_key', 'temperature', 'max_tokens']})

        logger.info(f"创建Gemini模型: {model_name}")
        return ChatGoogleGenerativeAI(**params)

    @classmethod
    def get_supported_models(cls) -> dict:
        """获取所有支持的模型列表"""
        return {
            "OpenAI": list(cls.OPENAI_MODELS.keys()),
            "Gemini": list(cls.GEMINI_MODELS.keys())
        }

    @classmethod
    def get_model_provider(cls, model_name: str) -> LLMProvider:
        """获取模型对应的提供商"""
        if model_name.startswith("gpt"):
            return LLMProvider.OPENAI
        elif model_name.startswith("gemini"):
            return LLMProvider.GEMINI
        else:
            raise ValueError(f"未知的模型: {model_name}")

    @classmethod
    def is_model_available(cls, model_name: str) -> bool:
        """检查模型是否可用（检查API密钥等）"""
        try:
            provider = cls.get_model_provider(model_name)

            if provider == LLMProvider.OPENAI:
                return bool(os.getenv("OPENAI_API_KEY"))
            elif provider == LLMProvider.GEMINI:
                return bool(os.getenv("GOOGLE_API_KEY"))

        except ValueError:
            return False

        return False

