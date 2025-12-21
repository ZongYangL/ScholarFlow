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
        "gpt-4.1": {"max_tokens": 8192, "temperature": 0.1},
        "gpt-4-turbo": {"max_tokens": 128000, "temperature": 0.1},
        "gpt-4o": {"max_tokens": 128000, "temperature": 0.1},
        "gpt-5.2": {"max_tokens": 128000, "temperature": 0.1},
        "gpt-5.2-chat": {"max_tokens": 128000, "temperature": 0.1},
        "gpt-5.2-reasoning": {"max_tokens": 128000, "temperature": 0.1},
        "deepseek-coder": {"max_tokens": 128000, "temperature": 0.1},
    }

    GEMINI_MODELS = {
        "gemini-pro": {"max_tokens": 8192, "temperature": 0.1},
        "gemini-pro-vision": {"max_tokens": 4096, "temperature": 0.1},
        "gemini-1.5-pro": {"max_tokens": 8192, "temperature": 0.1},
        "gemini-1.5-flash": {"max_tokens": 8192, "temperature": 0.1},
        "gemini-3-pro-preview": {"max_tokens": 8192, "temperature": 0.1},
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
            # OpenAI 或 DeepSeek 模型 (均使用 OpenAI 协议)
            if model_name.startswith("gpt") or model_name.startswith("deepseek"):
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
    def _get_model_config(cls, model_name: str) -> dict:
        """获取模型配置，支持跨提供商查找"""
        config = cls.OPENAI_MODELS.get(model_name)
        if config:
            return config

        config = cls.GEMINI_MODELS.get(model_name)
        if config:
            return config

        # 默认配置
        logger.warning(f"模型 {model_name} 不在预定义配置中，使用默认参数")
        return {"max_tokens": 4096, "temperature": 0.1}

    @classmethod
    def _create_openai_llm(cls, model_name: str, **kwargs) -> ChatOpenAI:
        """创建OpenAI模型"""
        # 获取API密钥
        api_key = kwargs.get('api_key') or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("未设置OPENAI_API_KEY环境变量")

        # 获取API Base URL
        base_url = kwargs.get('base_url') or os.getenv("OPENAI_API_BASE")

        # 获取模型配置
        model_config = cls._get_model_config(model_name)

        # 合并参数
        params = {
            "api_key": api_key,
            "model": model_name,
            "temperature": kwargs.get('temperature', model_config.get('temperature', 0.1)),
        }

        # 针对某些网关冲突，如果用户没显式传 max_tokens，我们尝试从配置获取
        max_tokens = kwargs.get('max_tokens') or model_config.get('max_tokens')
        if max_tokens:
            # 特殊处理：如果模型是 gemini 且走 OpenAI 兼容模式，
            # 某些网关（如 AIGC）会自动添加参数导致冲突。
            # 这种情况下，我们不设置顶层的 max_tokens，让网关使用默认值。
            if "gemini" in model_name.lower():
                logger.info(f"检测到 Gemini 模型走 OpenAI 兼容模式，为避免冲突，不显式设置 max_tokens")
            else:
                params["max_tokens"] = max_tokens

        if base_url:
            # 移除末尾的 /chat/completions，LangChain 会自动补全
            base_url = base_url.replace("/chat/completions", "")
            params["base_url"] = base_url
            logger.info(f"使用自定义 API Base: {base_url}")

        # 添加其他用户参数 (如 extra_body)
        params.update({k: v for k, v in kwargs.items()
                    if k not in ['api_key', 'temperature', 'max_tokens', 'base_url']})

        logger.info(f"创建OpenAI模型: {model_name}")
        return ChatOpenAI(**params)

    @classmethod
    def _create_gemini_llm(cls, model_name: str, **kwargs) -> ChatGoogleGenerativeAI:
        """创建Google Gemini模型"""
        # 获取API Base URL
        api_base = kwargs.get('base_url') or os.getenv("GOOGLE_API_BASE")

        # 如果配置了 api_base 且是方案 B (OpenAI 兼容模式)
        if api_base and ("/v1" in api_base or "openai" in api_base.lower()):
            logger.info(f"检测到 Gemini 使用 OpenAI 兼容模式 (方案 B), 转发至 OpenAI 类处理")
            return cls._create_openai_llm(model_name, **kwargs)

        # 获取API密钥
        api_key = kwargs.get('api_key') or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("未设置GOOGLE_API_KEY环境变量")

        # 获取模型配置
        model_config = cls._get_model_config(model_name)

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
        if model_name.startswith("gpt") or model_name.startswith("deepseek"):
            return LLMProvider.OPENAI
        elif model_name.startswith("gemini"):
            return LLMProvider.GEMINI
        else:
            raise ValueError(f"未知的模型: {model_name}")

    @classmethod
    def is_model_available(cls, model_name: str) -> bool:
        """检查模型是否可用（检查API密钥等）"""
        try:
            # 只要能识别提供商且对应的 Key 存在即可
            if model_name.startswith("gpt") or model_name.startswith("deepseek"):
                return bool(os.getenv("OPENAI_API_KEY"))
            elif model_name.startswith("gemini"):
                # Gemini 可能走 OpenAI 兼容模式，也可能走原生模式
                return bool(os.getenv("GOOGLE_API_KEY") or os.getenv("OPENAI_API_KEY"))
        except Exception:
            return False
        return False

