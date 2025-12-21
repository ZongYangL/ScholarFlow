import os
import sys

from dotenv import load_dotenv

# 确保可以导入 app 模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app.services.llm_factory import LLMFactory
    print("✅ 成功导入 LLMFactory")
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    sys.exit(1)

def run_check():
    # 1. 加载 .env
    load_dotenv()
    print("🔍 已加载 .env 配置")

    # 2. 获取配置
    # 优先从环境变量获取要测试的模型，如果没有则默认用 deepseek-coder
    model_name = os.getenv("DEFAULT_LLM_MODEL", "deepseek-coder")

    # 根据模型前缀决定使用哪个 Key 和 Base
    if model_name.startswith("deepseek") or model_name.startswith("gpt"):
        api_key = os.getenv("OPENAI_API_KEY")
        api_base = os.getenv("OPENAI_API_BASE")
    else:
        api_key = os.getenv("GOOGLE_API_KEY")
        api_base = os.getenv("GOOGLE_API_BASE")

    if not api_key:
        print(f"❌ 错误: 未找到适用于 {model_name} 的 API Key")
        return

    print(f"\n🚀 正在测试模型: {model_name}")
    print(f"📍 API Base: {api_base}")
    print(f"🔑 API Key 前缀: {api_key[:8]}...")

    try:
        # 3. 创建 LLM 实例
        # 统一开启流式输出以获得更好的体验
        llm = LLMFactory.create_llm(
            model_name,
            streaming=True,
            max_tokens=1024
        )

        print(f"\n📡 正在发送测试请求...")
        print("🤖 模型回复: ", end="", flush=True)

        for chunk in llm.stream("给我说2个科学家的名字"):
            print(chunk.content, end="", flush=True)

        print("\n\n✅ 测试成功！")

    except Exception as e:
        print(f"\n❌ {model_name} 测试失败: {str(e)}")

if __name__ == "__main__":
    run_check()

