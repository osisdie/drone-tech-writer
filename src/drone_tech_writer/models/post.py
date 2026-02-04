"""Tech post data model for drone technology content."""

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from slugify import slugify

from drone_tech_writer.config import Language
from drone_tech_writer.models.topic import ImageRef, Reference, TopicCategory


@dataclass
class TechPost:
    """A completed drone tech post ready for export."""

    title: str
    category: TopicCategory
    post_date: date
    tags: list[str]
    content: str  # The markdown content body (200-400 words for social media)
    images: list[ImageRef] = field(default_factory=list)
    references: list[Reference] = field(default_factory=list)
    language: Language = Language.EN

    @property
    def filename(self) -> str:
        """Generate filename in YYYYMMDD_slug-title.md format."""
        date_str = self.post_date.strftime("%Y%m%d")
        # Create slug from title, limit length
        title_slug = slugify(self.title, max_length=50, word_boundary=True)
        return f"{date_str}_{title_slug}.md"

    def format_for_export(self) -> str:
        """Format the post in the drone tech export format."""
        # Build tags section
        tags_section = "\n".join(f"- #{tag}" for tag in self.tags)

        # Build images section
        images_md = ""
        if self.images:
            images_md = "\n".join(f"![{img.caption}]({img.url})" for img in self.images)
            images_md = f"\n**Images**\n\n{images_md}\n"

        # Build references section
        references_md = ""
        if self.references:
            ref_lines = []
            for ref in self.references:
                source_note = f" ({ref.source})" if ref.source else ""
                ref_lines.append(f"*   [{ref.title}]({ref.url}){source_note}")
            references_md = "\n".join(ref_lines)

        # Combine into final format
        return f"""# Title
`{self.title}`

# Date
`{self.post_date.isoformat()}`

# Category
`{self.category.value}`

# Language
`{self.language.value}`

# Tags
{tags_section}

# Content
```md
**References**

{references_md}
{images_md}
{self.content}
```"""

    def save(self, output_dir: Path) -> Path:
        """Save the post to the output directory.

        Args:
            output_dir: Directory to save the post

        Returns:
            Path to the saved file
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / self.filename
        output_path.write_text(self.format_for_export(), encoding="utf-8")
        return output_path
