from typing import Dict, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


class ResearchPlanner:
    def __init__(self, model: str = "gpt-4o"):
        self.llm = ChatOpenAI(model=model, temperature=0.3)
        self.query_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a research planning assistant. Given a topic and its keywords, "
                       "generate specific search queries to maximize relevant results."),
            ("human", "Topic: {topic_name}\nKeywords: {keywords}\n"
                      "Generate 3-5 specific search queries for academic papers and web content.")
        ])
        self.refine_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a research quality analyst. Given findings, identify gaps "
                       "and suggest follow-up queries."),
            ("human", "Topic: {topic_name}\nFindings so far: {findings}\n"
                      "What gaps remain? Suggest 2-3 follow-up queries.")
        ])

    def generate_queries(self, topic: Dict) -> List[str]:
        chain = self.query_prompt | self.llm
        response = chain.invoke({
            "topic_name": topic["name"],
            "keywords": ", ".join(topic.get("keywords", []))
        })
        queries = [q.strip("- ").strip() for q in response.content.split("\n") if q.strip()]
        return queries[:5]

    def identify_gaps(self, topic: Dict, findings: List[Dict]) -> List[str]:
        summary = "\n".join([f"- {f.get('title', 'Untitled')}: {f.get('summary', 'No summary')[:200]}"
                             for f in findings[:10]])
        chain = self.refine_prompt | self.llm
        response = chain.invoke({
            "topic_name": topic["name"],
            "findings": summary
        })
        queries = [q.strip("- ").strip() for q in response.content.split("\n") if q.strip()]
        return queries[:3]
