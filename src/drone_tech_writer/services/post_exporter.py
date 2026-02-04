"""Post export service to save posts to the filesystem."""

from pathlib import Path

from drone_tech_writer.config import get_settings
from drone_tech_writer.models.post import TechPost


class PostExporter:
    """Service to export posts to the filesystem."""

    def __init__(self, output_dir: Path | None = None) -> None:
        self.output_dir = output_dir or get_settings().output_dir

    def export(self, post: TechPost) -> Path:
        """Export a post to the output directory.

        Args:
            post: The TechPost to export

        Returns:
            Path to the saved file
        """
        return post.save(self.output_dir)

    def preview(self, post: TechPost) -> str:
        """Generate a preview of the post without saving.

        Args:
            post: The TechPost to preview

        Returns:
            The formatted post content
        """
        return post.format_for_export()

    def get_output_path(self, post: TechPost) -> Path:
        """Get the output path for a post without saving.

        Args:
            post: The TechPost

        Returns:
            Path where the post would be saved
        """
        return self.output_dir / post.filename
