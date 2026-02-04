"""CLI entry point for the Drone Tech Writer."""

from pathlib import Path

import typer

from drone_tech_writer.clients.llm_client import LLMClient, LLMError
from drone_tech_writer.clients.web_searcher import WebSearcher
from drone_tech_writer.config import Language, get_settings
from drone_tech_writer.models.topic import TopicCategory
from drone_tech_writer.services.post_exporter import PostExporter
from drone_tech_writer.services.post_writer import PostWriter
from drone_tech_writer.services.slack_notifier import SlackNotifier
from drone_tech_writer.services.tech_researcher import TechResearcher
from drone_tech_writer.services.topic_selector import TopicSelector

app = typer.Typer(
    name="drone-writer",
    help="AI-powered daily drone technology post writer",
)


def _parse_category(value: str) -> TopicCategory | None:
    """Parse category string to TopicCategory enum."""
    if not value:
        return None

    # Try exact match first
    try:
        return TopicCategory(value)
    except ValueError:
        pass

    # Try case-insensitive match
    value_upper = value.upper().replace("-", "_").replace(" ", "_")
    for cat in TopicCategory:
        if cat.name == value_upper or cat.value.upper().replace(" ", "_").replace("/", "_") == value_upper:
            return cat

    # Partial match
    for cat in TopicCategory:
        if value_upper in cat.name or value_upper in cat.value.upper():
            return cat

    return None


@app.command()
def generate(
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        "-n",
        help="Preview the post without saving or notifying",
    ),
    category: str | None = typer.Option(
        None,
        "--category",
        "-c",
        help="Topic category (YOLO, Edge AI, Sensors, etc.). Use 'drone-writer topics' to list all.",
    ),
    topic: str | None = typer.Option(
        None,
        "--topic",
        "-t",
        help="Specific topic title to write about",
    ),
    lang: str | None = typer.Option(
        None,
        "--lang",
        "-l",
        help="Output language (en or zh-TW)",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        "-o",
        help="Output directory (default: output/drone-posts)",
    ),
) -> None:
    """Generate a daily drone tech post.

    This command orchestrates the full workflow:
    1. Select or generate a topic
    2. Research the topic (web search + LLM synthesis)
    3. Generate post content using LLM
    4. Export to file
    5. Send Slack notification
    """
    settings = get_settings()

    # Determine language
    language = settings.language
    if lang:
        try:
            language = Language(lang)
        except ValueError:
            typer.echo(f"❌ Invalid language: {lang}. Use 'en' or 'zh-TW'.")
            raise typer.Exit(1) from None

    # Parse category if provided
    topic_category = None
    if category:
        topic_category = _parse_category(category)
        if not topic_category:
            typer.echo(f"❌ Unknown category: {category}")
            typer.echo("Use 'drone-writer topics' to see available categories.")
            raise typer.Exit(1)

    # Initialize clients
    llm = LLMClient(language=language)
    try:
        searcher = WebSearcher()
    except ValueError as e:
        typer.echo(f"❌ {e}")
        typer.echo("Please configure TAVILY_API_KEY or SERPER_API_KEY in your .env file.")
        raise typer.Exit(1) from None

    # Initialize services
    selector = TopicSelector(llm, language)
    researcher = TechResearcher(llm, searcher, language)
    writer = PostWriter(llm, language)
    exporter = PostExporter(output_dir or settings.output_dir)
    notifier = SlackNotifier()

    lang_label = "繁體中文" if language == Language.ZH_TW else "English"
    typer.echo(f"🚁 Starting drone tech post generation ({lang_label})...")

    try:
        # Step 1: Select/generate topic
        if topic:
            typer.echo(f"📝 Using specified topic: {topic}")
        elif topic_category:
            typer.echo(f"📂 Generating topic for category: {topic_category.value}")
        else:
            typer.echo("🎲 Selecting random category...")

        tech_topic = selector.generate_topic(category=topic_category, topic_title=topic)
        typer.echo(f"✅ Topic: {tech_topic.title}")
        typer.echo(f"   Category: {tech_topic.category.value}")
        if tech_topic.summary:
            typer.echo(f"   Summary: {tech_topic.summary[:100]}...")

        # Step 2: Research topic
        typer.echo("\n🔍 Researching topic...")
        tech_topic = researcher.research_topic(tech_topic)
        typer.echo(f"✅ Found {len(tech_topic.references)} references")
        if tech_topic.key_concepts:
            typer.echo(f"   Key concepts: {', '.join(tech_topic.key_concepts[:3])}")

        # Step 3: Generate post
        typer.echo("\n✍️ Generating post with LLM...")
        post = writer.write_post(tech_topic)
        typer.echo(f"✅ Generated: {post.title}")
    except LLMError as e:
        typer.echo(f"❌ {e}")
        raise typer.Exit(1) from None

    # Step 4: Preview or export
    if dry_run:
        typer.echo("\n" + "=" * 60)
        typer.echo("DRY RUN - Post preview:")
        typer.echo("=" * 60)
        typer.echo(exporter.preview(post))
        typer.echo("=" * 60)
        typer.echo(f"Would save to: {exporter.get_output_path(post)}")
    else:
        typer.echo("\n💾 Exporting post...")
        output_path = exporter.export(post)
        typer.echo(f"✅ Saved to: {output_path}")

        # Step 5: Notify
        typer.echo("\n📢 Sending Slack notification...")
        if notifier.notify(post, output_path):
            typer.echo("✅ Slack notification sent!")
        else:
            typer.echo("⚠️ Slack webhook not configured, skipping notification")

    typer.echo("\n🎉 Done!")


@app.command()
def topics() -> None:
    """List all available topic categories."""
    settings = get_settings()
    language = settings.language

    typer.echo("📂 Available Topic Categories:\n")
    for value, description in TopicCategory.list_all(language):
        typer.echo(f"  • {value}")
        typer.echo(f"    {description}\n")


@app.command()
def config() -> None:
    """Display current configuration (with secrets masked)."""
    settings = get_settings()

    typer.echo("📋 Current Configuration:\n")
    typer.echo(f"   OpenRouter Model: {settings.openrouter_model}")
    typer.echo(f"   OpenRouter API Key: {'*' * 10}...{settings.openrouter_api_key.get_secret_value()[-4:]}")
    typer.echo(f"   Language: {settings.language.value}")
    typer.echo(f"   Output Directory: {settings.output_dir}")

    if settings.tavily_api_key:
        typer.echo(f"   Tavily API Key: {'*' * 10}...configured")
    else:
        typer.echo("   Tavily API Key: Not configured")

    if settings.serper_api_key:
        typer.echo(f"   Serper API Key: {'*' * 10}...configured")
    else:
        typer.echo("   Serper API Key: Not configured")

    if settings.slack_webhook_url:
        typer.echo(f"   Slack Webhook: {'*' * 20}...configured")
    else:
        typer.echo("   Slack Webhook: Not configured")


if __name__ == "__main__":
    app()
