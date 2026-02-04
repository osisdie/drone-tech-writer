"""Web search client for gathering tech news and references."""

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from drone_tech_writer.config import get_settings
from drone_tech_writer.models.topic import Reference


class WebSearcher:
    """Client for web search APIs (Tavily or Serper)."""

    def __init__(self) -> None:
        settings = get_settings()
        self.tavily_key = settings.tavily_api_key.get_secret_value() if settings.tavily_api_key else None
        self.serper_key = settings.serper_api_key.get_secret_value() if settings.serper_api_key else None

        if not self.tavily_key and not self.serper_key:
            raise ValueError("Either TAVILY_API_KEY or SERPER_API_KEY must be configured")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    def search(self, query: str, max_results: int = 5) -> list[dict]:
        """Search the web for relevant content.

        Args:
            query: Search query string
            max_results: Maximum number of results to return

        Returns:
            List of search result dictionaries with keys: title, url, snippet, source
        """
        if self.tavily_key:
            return self._search_tavily(query, max_results)
        return self._search_serper(query, max_results)

    def _search_tavily(self, query: str, max_results: int) -> list[dict]:
        """Search using Tavily API.

        Args:
            query: Search query
            max_results: Max results

        Returns:
            List of result dictionaries
        """
        with httpx.Client() as client:
            response = client.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": self.tavily_key,
                    "query": query,
                    "search_depth": "advanced",
                    "max_results": max_results,
                    "include_domains": [
                        "arxiv.org",
                        "github.com",
                        "ieee.org",
                        "medium.com",
                        "towardsdatascience.com",
                        "nvidia.com",
                        "dji.com",
                    ],
                },
                timeout=30.0,
            )
            response.raise_for_status()
            data = response.json()

        results = []
        for item in data.get("results", [])[:max_results]:
            results.append(
                {
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "snippet": item.get("content", "")[:500],
                    "source": self._extract_source(item.get("url", "")),
                }
            )
        return results

    def _search_serper(self, query: str, max_results: int) -> list[dict]:
        """Search using Serper API.

        Args:
            query: Search query
            max_results: Max results

        Returns:
            List of result dictionaries
        """
        with httpx.Client() as client:
            response = client.post(
                "https://google.serper.dev/search",
                headers={
                    "X-API-KEY": self.serper_key,
                    "Content-Type": "application/json",
                },
                json={
                    "q": query,
                    "num": max_results,
                },
                timeout=30.0,
            )
            response.raise_for_status()
            data = response.json()

        results = []
        for item in data.get("organic", [])[:max_results]:
            results.append(
                {
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "snippet": item.get("snippet", "")[:500],
                    "source": self._extract_source(item.get("link", "")),
                }
            )
        return results

    def _extract_source(self, url: str) -> str:
        """Extract a source name from URL.

        Args:
            url: The URL

        Returns:
            Source name (e.g., "arXiv", "GitHub", "IEEE")
        """
        source_mapping = {
            "arxiv.org": "arXiv",
            "github.com": "GitHub",
            "ieee.org": "IEEE",
            "nvidia.com": "NVIDIA",
            "dji.com": "DJI",
            "medium.com": "Medium",
            "towardsdatascience.com": "Towards Data Science",
            "youtube.com": "YouTube",
        }

        url_lower = url.lower()
        for domain, source in source_mapping.items():
            if domain in url_lower:
                return source

        # Extract domain name as fallback
        try:
            from urllib.parse import urlparse

            parsed = urlparse(url)
            domain = parsed.netloc.replace("www.", "")
            return domain.split(".")[0].title()
        except Exception:
            return "Web"

    def search_for_topic(self, topic: str, category: str) -> tuple[str, list[Reference]]:
        """Search for information about a drone tech topic.

        Args:
            topic: The topic to search for
            category: The topic category for context

        Returns:
            Tuple of (raw_results_text, list_of_references)
        """
        # Construct search queries
        queries = [
            f"{topic} drone UAV technology 2024 2025",
            f"{topic} {category} latest developments",
        ]

        all_results = []
        seen_urls = set()

        for query in queries:
            results = self.search(query, max_results=3)
            for r in results:
                if r["url"] not in seen_urls:
                    all_results.append(r)
                    seen_urls.add(r["url"])

        # Format results for LLM consumption
        results_text = "\n\n".join(
            f"**{r['title']}** ({r['source']})\n{r['snippet']}\nURL: {r['url']}" for r in all_results
        )

        # Create Reference objects
        references = [Reference(title=r["title"], url=r["url"], source=r["source"]) for r in all_results[:5]]

        return results_text, references
