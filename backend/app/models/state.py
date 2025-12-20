from datetime import datetime
from typing import TypedDict, Dict, List, Optional


class ScholarState(TypedDict):
    """LangGraph状态定义"""
    # 输入信息
    task_input: str                    # 用户原始输入
    query_keywords: List[str]          # 提取的关键词

    # ArXiv论文相关
    arxiv_paper_meta: Optional[Dict]   # 论文元数据(Title, URL, Authors等)
    paper_content: Optional[str]       # 论文全文内容
    research_summary: Optional[str]     # 研究综述

    # 代码相关
    code_content: Optional[str]        # 当前版本的代码
    code_version: int = 0               # 代码版本号

    # 执行状态
    execution_status: str               # 'success' | 'error' | 'pending'
    execution_logs: Optional[str]      # 运行时 stdout/stderr
    execution_artifacts: List[str]     # 生成的文件路径

    # 评审结果
    review_feedback: Optional[str]     # 评审意见
    is_approved: bool = False          # 是否通过评审

    # 控制信息
    iteration_count: int = 0           # 迭代计数器
    error_history: List[str]          # 历史错误记录
    current_agent: str = ""           # 当前执行的Agent

    # 元数据
    created_at: datetime
    updated_at: datetime


class ArXivPaperMetadata(TypedDict):
    """ArXiv论文元数据"""
    id: str
    title: str
    authors: List[str]
    abstract: str
    published: str
    pdf_url: str
    categories: List[str]


class ExecutionResult(TypedDict):
    """代码执行结果"""
    return_code: int
    stdout: str
    stderr: str
    artifacts: List[str]
    execution_time: float
    success: bool

