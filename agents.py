from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import AIMessage
from tools import web_search , scrape_url
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
import os
import re
from urllib.parse import quote_plus

try:
    import streamlit as st
except Exception:
    st = None

load_dotenv()


def _get_secret(name: str):
    if st is None:
        return None
    try:
        return st.secrets.get(name)
    except Exception:
        return None


def _configure_api_key(name: str):
    value = os.getenv(name) or _get_secret(name)
    if value:
        os.environ[name] = value
    return value


def _extract_topic(inputs):
    messages = inputs.get("messages") or []
    if not messages:
        return "the requested topic"
    last_message = messages[-1]
    if isinstance(last_message, tuple) and len(last_message) > 1:
        content = last_message[1]
    else:
        content = getattr(last_message, "content", str(last_message))
    match = re.search(r"about:\s*(.+)$", content, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip()
    return content.strip() or "the requested topic"


def _extract_urls(text: str) -> list[str]:
    return re.findall(r"https?://[^\s)\]}>]+", text)


class _SafeInvoker:
    def __init__(self, primary, fallback):
        self.primary = primary
        self.fallback = fallback

    def invoke(self, inputs):
        try:
            return self.primary.invoke(inputs)
        except Exception:
            return self.fallback(inputs)


def _fallback_search(inputs):
    topic = _extract_topic(inputs)
    content = web_search.invoke({"query": topic})
    return {"messages": [AIMessage(content=content)]}


def _fallback_reader(inputs):
    topic = _extract_topic(inputs)
    messages = inputs.get("messages") or []
    search_text = ""
    if messages:
        last_message = messages[-1]
        if isinstance(last_message, tuple) and len(last_message) > 1:
            search_text = last_message[1]
        else:
            search_text = getattr(last_message, "content", str(last_message))
    urls = _extract_urls(search_text)
    if urls:
        scraped = scrape_url.invoke({"url": urls[0]})
    else:
        scraped = f"No direct URL found for {topic}. Review the search results and refine the topic."
    return {"messages": [AIMessage(content=scraped)]}


def _fallback_writer(inputs):
    topic = inputs.get("topic", "the topic")
    research = inputs.get("research", "")
    urls = _extract_urls(research)
    lines = [line.strip() for line in research.splitlines() if line.strip()]
    key_points = []
    for line in lines:
        if len(key_points) >= 3:
            break
        if line.lower().startswith(("title:", "snippet:", "search results", "detailed scraped content")):
            continue
        key_points.append(line[:220])
    if not key_points:
        key_points = ["The available sources did not provide enough structured content to extract detailed findings."]
    sources = "\n".join(f"- {url}" for url in dict.fromkeys(urls)) if urls else "- No URLs extracted from the available research."
    return (
        f"# Research Report: {topic}\n\n"
        f"## Introduction\n"
        f"This report summarizes the available web research for {topic}. When external AI services are unavailable, the app falls back to a deterministic summary so the pipeline still completes.\n\n"
        f"## Key Findings\n"
        + "\n".join(f"- {point}" for point in key_points)
        + f"\n\n## Conclusion\n"
        f"The research pipeline completed using fallback processing. For deeper analysis, provide valid API keys and rerun the app.\n\n"
        f"## Sources\n{sources}"
    )


def _fallback_critic(inputs):
    report = inputs.get("report", "")
    score = 6
    if "## Key Findings" in report:
        score += 1
    if "## Sources" in report:
        score += 1
    if len(report) > 1200:
        score += 1
    score = min(score, 10)
    return (
        f"Score: {score}/10\n\n"
        "Strengths:\n"
        "- The pipeline completed without external model dependencies.\n"
        "- The report is structured and readable.\n\n"
        "Areas to Improve:\n"
        "- Add valid Nexus and Tavily secrets for richer analysis.\n"
        "- Expand the sources section with more primary references.\n\n"
        "One line verdict:\n"
        "Solid fallback report; useful, but not as deep as an API-backed run."
    )

#model setup
nexus_api_key = _configure_api_key("NEXUS_API_KEY")
nexus_base_url = _configure_api_key("NEXUS_BASE_URL") or "https://nexusapi.navigatelabs.ai"
nexus_model = _configure_api_key("NEXUS_MODEL") or "nova-micro"
llm = ChatOpenAI(
    model=nexus_model,
    api_key=nexus_api_key or "missing",
    base_url=nexus_base_url,
    temperature=0,
)


#1st agent
def build_search_agent():
    primary = create_agent(
        model = llm,
        tools= [web_search]
    )
    return _SafeInvoker(primary, _fallback_search)

#2nd agent

def build_reader_agent():
    primary = create_agent(
        model = llm,
        tools = [scrape_url]
    )
    return _SafeInvoker(primary, _fallback_reader)


#writer chain

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])

writer_chain = _SafeInvoker(writer_prompt | llm | StrOutputParser(), _fallback_writer)

#critic_chain

critic_prompt = ChatPromptTemplate.from_messages([
     ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])

critic_chain = _SafeInvoker(critic_prompt | llm | StrOutputParser(), _fallback_critic)