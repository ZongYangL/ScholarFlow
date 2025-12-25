import hashlib
import logging
import os
from pathlib import Path
from typing import List, Dict, Optional

import chromadb
import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class RAGService:
    """RAG（检索增强生成）服务"""

    def __init__(self, persist_directory: str = "./chroma_db", collection_name: str = "papers"):
        self.persist_directory = persist_directory
        self.collection_name = collection_name

        # 创建持久化目录
        Path(persist_directory).mkdir(parents=True, exist_ok=True)

        # 初始化ChromaDB
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

        # 初始化嵌入模型（支持多源）
        try:
            embedding_source = os.getenv("EMBEDDING_SOURCE", "modelscope").lower()

            if embedding_source == "modelscope":
                # 使用ModelScope国内镜像
                logger.info("使用ModelScope作为嵌入模型源")
                # 设置ModelScope环境变量
                os.environ["MODELSCOPE_API_KEY"] = os.getenv("MODELSCOPE_API_KEY", "")
                os.environ["MODELSCOPE_BASE_URL"] = "https://modelscope.cn/api/v1"

                # 尝试从ModelScope加载模型
                try:
                    import importlib.util
                    if importlib.util.find_spec("modelscope") is None:
                        raise ImportError("modelscope包未安装")

                    from modelscope.hub.snapshot_download import snapshot_download

                    logger.info("检测到modelscope包，尝试下载模型...")

                    # 下载模型到本地缓存
                    model_dir = snapshot_download('AI-ModelScope/all-MiniLM-L6-v2',
                                                cache_dir='./modelscope_cache')
                    logger.info(f"ModelScope模型下载完成: {model_dir}")

                    # 使用本地路径初始化SentenceTransformer
                    self.embedding_model = SentenceTransformer(model_dir)
                    logger.info("成功从ModelScope加载嵌入模型")

                except ImportError as e:
                    logger.warning(f"modelscope包未安装或导入失败: {str(e)}，尝试使用HuggingFace")
                    self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                except Exception as e:
                    logger.warning(f"ModelScope加载失败，降级到HuggingFace: {str(e)}")
                    self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

            elif embedding_source == "huggingface":
                # 使用HuggingFace（需要代理）
                logger.info("使用HuggingFace作为嵌入模型源")
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            else:
                # 默认使用ModelScope
                logger.info("使用默认ModelScope源")
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

        except Exception as e:
            logger.error(f"加载嵌入模型失败: {str(e)}")
            self.embedding_model = None

        logger.info(f"RAG服务初始化完成，集合 {collection_name} 包含 {self.collection.count()} 个文档")

    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """将文本分割成块"""
        if not text:
            return []

        words = text.split()
        chunks = []

        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            if chunk_words:
                chunk = " ".join(chunk_words)
                chunks.append(chunk)

        return chunks

    def _generate_chunk_id(self, content: str, paper_id: str, chunk_index: int) -> str:
        """生成块ID"""
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        return f"{paper_id}_chunk_{chunk_index}_{content_hash}"

    async def add_paper(self, paper_id: str, title: str, content: str, metadata: Dict = None) -> bool:
        """添加论文到向量数据库"""
        try:
            # 分割文本
            chunks = self._chunk_text(content)
            if not chunks:
                logger.warning(f"论文 {paper_id} 没有有效内容")
                return False

            # 生成嵌入向量
            if self.embedding_model:
                embeddings = self.embedding_model.encode(chunks, convert_to_numpy=True)
            else:
                # 如果没有嵌入模型，使用随机向量（仅用于测试）
                embeddings = np.random.rand(len(chunks), 384).astype(np.float32)

            # 准备文档
            documents = []
            metadatas = []
            ids = []

            # 清洗元数据，确保所有值都是简单类型
            clean_metadata = {}
            if metadata:
                for k, v in metadata.items():
                    if isinstance(v, list):
                        clean_metadata[k] = ", ".join(map(str, v))
                    else:
                        clean_metadata[k] = v

            for i, chunk in enumerate(chunks):
                chunk_id = self._generate_chunk_id(chunk, paper_id, i)
                chunk_metadata = {
                    "paper_id": paper_id,
                    "title": title,
                    "chunk_index": i,
                    "chunk_count": len(chunks),
                    **clean_metadata
                }

                documents.append(chunk)
                metadatas.append(chunk_metadata)
                ids.append(chunk_id)

            # 添加到ChromaDB
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
                embeddings=embeddings.tolist()
            )

            logger.info(f"成功添加论文 {paper_id}，共 {len(chunks)} 个块")
            return True

        except Exception as e:
            logger.error(f"添加论文失败: {str(e)}")
            return False

    async def search_similar(self, query: str, top_k: int = 5, paper_id: Optional[str] = None) -> List[Dict]:
        """搜索相似内容"""
        try:
            # 生成查询向量
            if self.embedding_model:
                query_embedding = self.embedding_model.encode([query], convert_to_numpy=True)
            else:
                query_embedding = np.random.rand(1, 384).astype(np.float32)

            # 构建过滤条件
            where_filter = None
            if paper_id:
                where_filter = {"paper_id": paper_id}

            # 执行搜索
            results = self.collection.query(
                query_embeddings=query_embedding.tolist(),
                n_results=top_k,
                where=where_filter,
                include=["documents", "metadatas", "distances"]
            )

            # 格式化结果
            search_results = []
            for i in range(len(results["documents"][0])):
                search_results.append({
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "score": 1 - results["distances"][0][i],  # 转换为相似度分数
                    "paper_id": results["metadatas"][0][i]["paper_id"],
                    "title": results["metadatas"][0][i]["title"],
                    "chunk_index": results["metadatas"][0][i]["chunk_index"]
                })

            logger.info(f"搜索到 {len(search_results)} 个相关片段")
            return search_results

        except Exception as e:
            logger.error(f"搜索失败: {str(e)}")
            return []

    async def get_paper_chunks(self, paper_id: str) -> List[Dict]:
        """获取论文的所有块"""
        try:
            results = self.collection.get(
                where={"paper_id": paper_id},
                include=["documents", "metadatas"]
            )

            chunks = []
            for i in range(len(results["documents"])):
                chunks.append({
                    "content": results["documents"][i],
                    "metadata": results["metadatas"][i]
                })

            # 按chunk_index排序
            chunks.sort(key=lambda x: x["metadata"]["chunk_index"])

            return chunks

        except Exception as e:
            logger.error(f"获取论文块失败: {str(e)}")
            return []

    def get_collection_stats(self) -> Dict:
        """获取集合统计信息"""
        try:
            count = self.collection.count()
            return {
                "collection_name": self.collection_name,
                "document_count": count,
                "persist_directory": self.persist_directory
            }
        except Exception as e:
            logger.error(f"获取统计信息失败: {str(e)}")
            return {}

    async def delete_paper(self, paper_id: str) -> bool:
        """删除论文"""
        try:
            # 获取要删除的文档ID
            results = self.collection.get(
                where={"paper_id": paper_id},
                include=["metadatas"]
            )

            if results["ids"]:
                self.collection.delete(ids=results["ids"])
                logger.info(f"成功删除论文 {paper_id}，共 {len(results['ids'])} 个块")
                return True
            else:
                logger.warning(f"未找到论文 {paper_id}")
                return False

        except Exception as e:
            logger.error(f"删除论文失败: {str(e)}")
            return False

