"""Topic selection service for choosing or generating drone tech topics."""

import re
from random import choice

from drone_tech_writer.clients.llm_client import LLMClient
from drone_tech_writer.config import Language, get_settings
from drone_tech_writer.models.topic import TechTopic, TopicCategory


class TopicSelector:
    """Service to select or generate drone tech topics."""

    def __init__(self, llm_client: LLMClient | None = None, language: Language | None = None) -> None:
        settings = get_settings()
        self.language = language or settings.language
        self.llm = llm_client or LLMClient(language=self.language)

    def select_random_category(self) -> TopicCategory:
        """Select a random topic category.

        Returns:
            A randomly selected TopicCategory
        """
        return choice(list(TopicCategory))

    def generate_topic(
        self,
        category: TopicCategory | None = None,
        topic_title: str | None = None,
    ) -> TechTopic:
        """Generate a topic for a post.

        Args:
            category: Specific category to use (random if not provided)
            topic_title: Specific topic title to use (generated if not provided)

        Returns:
            TechTopic with basic information filled in
        """
        # Select category if not provided
        if category is None:
            category = self.select_random_category()

        # If specific topic is provided, create basic TechTopic
        if topic_title:
            return TechTopic(
                category=category,
                title=topic_title,
                summary=f"A topic about {topic_title} in the {category.value} category.",
                language=self.language,
            )

        # Generate topic using LLM
        category_desc = TopicCategory.get_description(category, self.language)
        response = self.llm.generate_topic(category.value, category_desc)

        # Parse the response
        title, summary, key_concepts = self._parse_topic_response(response, category)

        return TechTopic(
            category=category,
            title=title,
            summary=summary,
            key_concepts=key_concepts,
            language=self.language,
        )

    def _parse_topic_response(self, response: str, category: TopicCategory) -> tuple[str, str, list[str]]:
        """Parse the LLM topic generation response.

        Args:
            response: Raw LLM response
            category: The topic category (for fallback)

        Returns:
            Tuple of (title, summary, key_concepts)
        """
        lines = response.strip().split("\n")

        title = f"{category.value} Technology Update"
        summary = ""
        key_concepts: list[str] = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Handle both English and Chinese labels
            lower_line = line.lower()

            if lower_line.startswith("title:") or line.startswith("標題："):
                title = re.sub(r"^(title:|標題：)\s*", "", line, flags=re.IGNORECASE).strip()
            elif lower_line.startswith("summary:") or line.startswith("摘要："):
                summary = re.sub(r"^(summary:|摘要：)\s*", "", line, flags=re.IGNORECASE).strip()
            elif lower_line.startswith("key concepts:") or line.startswith("關鍵概念："):
                concepts_str = re.sub(r"^(key concepts:|關鍵概念：)\s*", "", line, flags=re.IGNORECASE).strip()
                key_concepts = [c.strip() for c in concepts_str.split(",") if c.strip()]

        # If summary spans multiple lines, try to capture it
        if not summary and len(lines) > 1:
            # Find lines after title that aren't key concepts
            found_title = False
            summary_parts = []
            for line in lines:
                line = line.strip()
                lower_line = line.lower()

                if lower_line.startswith("title:") or line.startswith("標題："):
                    found_title = True
                    continue
                if lower_line.startswith("key concepts:") or line.startswith("關鍵概念："):
                    break
                if found_title and line and not lower_line.startswith("summary:") and not line.startswith("摘要："):
                    summary_parts.append(line)

            if summary_parts:
                summary = " ".join(summary_parts)

        return title, summary or f"An exploration of {category.value} technology.", key_concepts

    def list_categories(self) -> list[tuple[str, str]]:
        """List all available topic categories with descriptions.

        Returns:
            List of (category_value, description) tuples
        """
        return TopicCategory.list_all(self.language)
