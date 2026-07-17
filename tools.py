from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
from rich import print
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

_configure_api_key("TAVILY_API_KEY")
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def _fallback_search(query: str) -> str:
    try:
        search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
        resp = requests.get(search_url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text, "html.parser")
        results = []
        for item in soup.select("a.result__a")[:5]:
            title = item.get_text(" ", strip=True)
            url = item.get("href", "")
            snippet_block = item.find_parent("div", class_="result")
            snippet = ""
            if snippet_block:
                snippet_tag = snippet_block.select_one("a.result__snippet, div.result__snippet")
                if snippet_tag:
                    snippet = snippet_tag.get_text(" ", strip=True)
            results.append(f"Title: {title}\nURL: {url}\nSnippet: {snippet[:300]}\n")
        if results:
            return "\n----\n".join(results)
    except Exception as exc:
        return f"Search unavailable: {exc}"
    return "Search unavailable: no results returned."

@tool
def web_search(query : str) -> str:
    """Search the web for recent and reliable information on a topic . Returns Titles , URLs and snippets."""
    try:
        if os.getenv("TAVILY_API_KEY"):
            results = tavily.search(query=query,max_results=5)

            out = []

            for r in results['results']:
                out.append(
                    f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
                )

            return "\n----\n".join(out)
    except Exception:
        pass

    return _fallback_search(query)

@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL for deeper reading."""
    try:
        resp = requests.get(url, timeout=8, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)[:3000]
    except Exception as e:
        return f"Could not scrape URL: {str(e)}"