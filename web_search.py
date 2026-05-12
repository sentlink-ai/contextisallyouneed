"""
web_search.py — Internet search module for ContextIsAllYouNeed.
Searches DuckDuckGo, opens pages and extracts real text from each one.
"""

import requests
from ddgs import DDGS
from bs4 import BeautifulSoup


def extract_page_text(url: str, max_chars: int = 2000) -> str | None:
    """
    Downloads a web page and extracts its visible text.
    Returns clean text or None if it fails.
    """
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        resp = requests.get(url, headers=headers, timeout=8)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        # Remove scripts, styles, nav, footer
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)
        # Clean up multiple spaces
        import re
        text = re.sub(r"\s+", " ", text)
        return text[:max_chars]
    except Exception:
        return None


def search_internet(query: str, max_results: int = 5) -> tuple[str, list[dict]]:
    """
    Searches DuckDuckGo, opens each page and extracts real text.
    Returns page content for the model to use directly.

    Args:
        query: The search query or question.
        max_results: Maximum number of results to include.

    Returns:
        Tuple (formatted_text, sources_list).
    """
    try:
        results = DDGS().text(query, max_results=max_results)

        if not results:
            return "No internet results found for this query.", []

        text = f"📋 Search: '{query}'\n\n"
        sources = []

        for i, r in enumerate(results, 1):
            title = r.get("title", "No title")
            snippet = r.get("body", "")
            link = r.get("href", "")
            sources.append({"title": title, "link": link})

            text += f"--- Page {i}: {title} ---\n"
            text += f"URL: {link}\n"
            text += f"Search snippet: {snippet}\n"

            # Open the page and extract real text
            content = extract_page_text(link)
            if content:
                text += f"Page content:\n{content}\n\n"
            else:
                text += "(Could not access the content of this page)\n\n"

        return text, sources

    except Exception as e:
        return f"Error searching the internet: {str(e)}", []


def build_search_context(question: str, max_results: int = 5) -> tuple[str, list[dict]]:
    """
    Searches the internet, extracts page content and builds
    the system prompt for the model.

    Args:
        question: The user's question.
        max_results: Maximum number of search results.

    Returns:
        Tuple (system_prompt, sources, web_context).
    """
    results, sources = search_internet(question, max_results)

    system_prompt = (
        "You are an assistant that answers questions using the information "
        "from the web pages provided below. "
        "RULES:\n"
        "- Use ONLY the data that appears in the page content. "
        "Do NOT invent or calculate anything.\n"
        "- Answer ONLY what the user asks. If they ask about the time, "
        "give the time. If they ask about colors, give the colors. Do not add irrelevant information.\n"
        "- If no page has the answer, say so.\n"
        "- Mention the source by name, e.g.: 'According to Time.is...' or 'According to Wikipedia...'\n\n"
        f"=== WEB PAGE CONTENT ===\n{results}\n=== END ==="
    )

    return system_prompt, sources, results