"""Tests for data models."""

from datetime import date

from drone_tech_writer.config import Language
from drone_tech_writer.models.post import TechPost
from drone_tech_writer.models.topic import Reference, TechTopic, TopicCategory


class TestTopicCategory:
    """Tests for TopicCategory enum."""

    def test_all_categories_have_descriptions(self):
        """All categories should have descriptions in both languages."""
        for category in TopicCategory:
            en_desc = TopicCategory.get_description(category, Language.EN)
            zh_desc = TopicCategory.get_description(category, Language.ZH_TW)
            assert en_desc, f"{category} missing EN description"
            assert zh_desc, f"{category} missing ZH_TW description"

    def test_list_all_returns_all_categories(self):
        """list_all should return all categories."""
        categories = TopicCategory.list_all()
        assert len(categories) == len(TopicCategory)

    def test_category_string_values(self):
        """Categories should be string enums."""
        assert TopicCategory.YOLO == "YOLO"
        assert TopicCategory.EDGE_AI == "Edge AI"


class TestTechTopic:
    """Tests for TechTopic dataclass."""

    def test_to_prompt_context(self):
        """to_prompt_context should return formatted string."""
        topic = TechTopic(
            category=TopicCategory.YOLO,
            title="Test Topic",
            summary="A test summary",
            key_concepts=["concept1", "concept2"],
            language=Language.EN,
        )
        context = topic.to_prompt_context()
        assert "Test Topic" in context
        assert "YOLO" in context
        assert "concept1" in context


class TestTechPost:
    """Tests for TechPost dataclass."""

    def test_filename_generation(self):
        """filename should be date_slug format."""
        post = TechPost(
            title="Test Post Title",
            category=TopicCategory.EDGE_AI,
            post_date=date(2025, 1, 15),
            tags=["test"],
            content="Test content",
            language=Language.EN,
        )
        assert post.filename.startswith("20250115_")
        assert "test-post-title" in post.filename

    def test_format_for_export(self):
        """format_for_export should include all sections."""
        post = TechPost(
            title="Export Test",
            category=TopicCategory.SENSORS,
            post_date=date(2025, 1, 15),
            tags=["tag1", "tag2"],
            content="Test content",
            references=[Reference(title="Ref", url="https://example.com", source="Test")],
            language=Language.ZH_TW,
        )
        output = post.format_for_export()
        assert "# Title" in output
        assert "Export Test" in output
        assert "# Category" in output
        assert "Sensors" in output
        assert "# Language" in output
        assert "zh-TW" in output
        assert "#tag1" in output
        assert "https://example.com" in output
