import streamlit as st
from config.settings import Settings
from storage.vector_store import VectorStore
from agent.planner import ResearchPlanner
from storage.sqlite_store import SQLiteStore

st.set_page_config(page_title="Research Assistant", layout="wide")
st.title("Personal Research Assistant")

settings = Settings()
vector_store = VectorStore()
sqlite_store = SQLiteStore()
planner = ResearchPlanner()

tab1, tab2, tab3 = st.tabs(["Topics", "Search", "History"])

with tab1:
    st.header("Research Topics")
    for topic in settings.topics:
        with st.expander(f"**{topic['name']}** ({topic.get('schedule', 'daily')})"):
            st.write("Keywords:", ", ".join(topic.get("keywords", [])))
            st.write("Sources:", ", ".join(topic.get("sources", [])))

with tab2:
    st.header("Query Knowledge Base")
    query = st.text_input("Ask a research question:")
    if query:
        with st.spinner("Searching..."):
            results = vector_store.query(query, k=5)
            for doc in results:
                st.markdown(f"### {doc.metadata.get('title', 'Untitled')}")
                st.write(doc.metadata.get("url", ""))
                st.caption(doc.page_content[:500])

with tab3:
    st.header("Search History")
    articles = sqlite_store.get_articles("LLM Alignment")
    for a in articles[:10]:
        st.markdown(f"- [{a['title']}]({a['url']}) *({a.get('source', '')})*")

st.sidebar.header("Quick Actions")
if st.sidebar.button("Run Research Now"):
    st.sidebar.write("Research cycle started! Check reports/ for output.")

st.sidebar.header("Stats")
st.sidebar.metric("Topics Tracked", len(settings.topics))
st.sidebar.metric("Articles Found", "0")
