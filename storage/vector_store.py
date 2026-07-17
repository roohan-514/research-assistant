import logging
from typing import Dict, List
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain.schema import Document

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(self, persist_dir: str = "./chroma_db"):
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        self.db = Chroma(
            embedding_function=self.embeddings,
            persist_directory=persist_dir
        )

    def store_article(self, article: Dict) -> str:
        content = f"Title: {article.get('title', '')}\n"
        content += f"Authors: {', '.join(article.get('authors', []))}\n"
        content += f"Abstract: {article.get('abstract', '')}\n"
        content += f"Summary: {article.get('summary', '')}\n"
        content += f"Full Text: {article.get('full_text', '')[:5000]}"

        doc = Document(
            page_content=content,
            metadata={
                "title": article.get("title", ""),
                "url": article.get("url", ""),
                "source": article.get("source", ""),
                "published": article.get("published", ""),
            }
        )
        return self.db.add_documents([doc])[0]

    def query(self, query: str, k: int = 5) -> List[Document]:
        return self.db.similarity_search(query, k=k)

    def query_by_topic(self, topic: str, k: int = 5) -> List[Document]:
        results = self.db.similarity_search(topic, k=k)
        return results
