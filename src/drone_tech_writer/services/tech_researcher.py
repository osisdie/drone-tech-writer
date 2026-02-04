"""Tech researcher service for gathering topic materials."""

from drone_tech_writer.clients.llm_client import LLMClient
from drone_tech_writer.clients.web_searcher import WebSearcher
from drone_tech_writer.config import Language, get_settings
from drone_tech_writer.models.topic import TechTopic


class TechResearcher:
    """Service to research and gather materials for drone tech topics."""

    def __init__(
        self,
        llm_client: LLMClient | None = None,
        web_searcher: WebSearcher | None = None,
        language: Language | None = None,
    ) -> None:
        settings = get_settings()
        self.language = language or settings.language
        self.llm = llm_client or LLMClient(language=self.language)
        self.searcher = web_searcher or WebSearcher()

    def research_topic(self, topic: TechTopic) -> TechTopic:
        """Research and enrich a topic with gathered materials.

        Args:
            topic: The TechTopic to research

        Returns:
            Enriched TechTopic with research materials
        """
        # Search for relevant information
        search_results, references = self.searcher.search_for_topic(
            topic.title,
            topic.category.value,
        )

        # Use LLM to synthesize the research
        synthesis = self.llm.research_topic(
            topic.title,
            topic.summary,
            search_results,
        )

        # Parse the synthesis and update topic
        key_concepts, developments = self._parse_research_synthesis(synthesis)

        # Update topic with research materials
        if key_concepts:
            topic.key_concepts = key_concepts
        if developments:
            topic.recent_developments = developments
        topic.references = references

        return topic

    def _parse_research_synthesis(self, synthesis: str) -> tuple[list[str], list[str]]:
        """Parse the LLM research synthesis response.

        Args:
            synthesis: Raw LLM response

        Returns:
            Tuple of (key_concepts, recent_developments)
        """
        key_concepts: list[str] = []
        developments: list[str] = []

        current_section = None
        lines = synthesis.strip().split("\n")

        for line in lines:
            line = line.strip()
            if not line:
                continue

            lower_line = line.lower()

            # Detect section headers (English and Chinese)
            if "key concept" in lower_line or "關鍵概念" in line or "關鍵技術" in line:
                current_section = "concepts"
                continue
            elif "recent development" in lower_line or "最新發展" in line or "近期發展" in line:
                current_section = "developments"
                continue
            elif "practical application" in lower_line or "實際應用" in line:
                current_section = "applications"
                continue
            elif "key metric" in lower_line or "重要數據" in line or "效能指標" in line:
                current_section = "metrics"
                continue

            # Parse list items
            if line.startswith("-") or line.startswith("•") or line.startswith("*"):
                item = line.lstrip("-•* ").strip()
                if current_section == "concepts" and item:
                    key_concepts.append(item)
                elif current_section == "developments" and item:
                    developments.append(item)
            # Handle numbered lists
            elif len(line) > 2 and line[0].isdigit() and line[1] in ".)":
                item = line[2:].strip()
                if current_section == "concepts" and item:
                    key_concepts.append(item)
                elif current_section == "developments" and item:
                    developments.append(item)

        return key_concepts[:5], developments[:3]
