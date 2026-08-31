import os

from django.conf import settings
from langchain_core.embeddings import Embeddings
from openai import OpenAI


class CustomEmbeddings(Embeddings):
    def __init__(self, *, model=None, dimensions=None, batch_size=None):
        self.model = model or settings.INTERVIEW_RAG_EMBEDDING_MODEL
        self.dimensions = dimensions or settings.INTERVIEW_RAG_EMBEDDING_DIMENSIONS
        self.batch_size = batch_size or settings.INTERVIEW_RAG_EMBEDDING_BATCH_SIZE
        self.client = OpenAI(
            api_key=os.getenv("API_KEY"),
            base_url=os.getenv("API_BASE"),
            timeout=settings.INTERVIEW_RAG_EMBEDDING_TIMEOUT,
            max_retries=2,
        )

    def embed_documents(self, texts):
        if any(not text or not text.strip() for text in texts):
            raise ValueError('Embedding 输入不能为空')
        all_embeddings = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i: i + self.batch_size]
            response = self.client.embeddings.create(
                model=self.model,
                input=batch,
                dimensions=self.dimensions,
            )
            embeddings = [data.embedding for data in response.data]
            if len(embeddings) != len(batch):
                raise RuntimeError('Embedding 服务返回数量与输入不一致')
            if any(len(vector) != self.dimensions for vector in embeddings):
                raise RuntimeError('Embedding 服务返回了错误的向量维度')
            all_embeddings.extend(embeddings)
        if len(all_embeddings) != len(texts):
            raise RuntimeError('Embedding 结果不完整')
        return all_embeddings

    def embed_query(self, text):
        return self.embed_documents([text])[0]
