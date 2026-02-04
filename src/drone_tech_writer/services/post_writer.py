"""Post writing service using LLM to generate content."""

from datetime import date

from drone_tech_writer.clients.llm_client import LLMClient
from drone_tech_writer.config import Language, get_settings
from drone_tech_writer.models.post import TechPost
from drone_tech_writer.models.topic import TechTopic


class PostWriter:
    """Service to generate drone tech posts using LLM."""

    def __init__(self, llm_client: LLMClient | None = None, language: Language | None = None) -> None:
        settings = get_settings()
        self.language = language or settings.language
        self.llm = llm_client or LLMClient(language=self.language)

    def write_post(self, topic: TechTopic) -> TechPost:
        """Generate a complete tech post from a researched topic.

        Args:
            topic: TechTopic with research materials

        Returns:
            TechPost ready for export
        """
        # Generate post content
        topic_context = topic.to_prompt_context()
        content = self.llm.generate_post(topic_context)

        # Generate title
        title = self.llm.generate_title(topic.title, content)

        # Generate tags
        tags = self.llm.generate_tags(topic.category.value, content)

        return TechPost(
            title=title,
            category=topic.category,
            post_date=date.today(),
            tags=tags,
            content=content,
            images=topic.images,
            references=topic.references,
            language=self.language,
        )
