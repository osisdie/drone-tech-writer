# Drone Tech Writer

AI-powered daily drone technology post writer using LLMs and web research.

## Quick Start

```bash
# Install dependencies
pip install -e .

# Copy .env.example to .env and configure
cp .env.example .env
# Edit .env with your API keys (OpenRouter + Tavily or Serper)

# Generate a post
drone-writer generate --lang zh-TW --dry-run

# Specify category
drone-writer generate --category YOLO --lang en

# Specific topic
drone-writer generate --topic "YOLOv11 Edge Deployment" --dry-run

# List topic categories
drone-writer topics

# Show config
drone-writer config
```

## Project Structure

```
src/drone_tech_writer/
├── main.py           # CLI entry point (typer)
├── config.py         # Pydantic Settings (.env loading, Language enum)
├── models/           # Data models (TechTopic, TechPost, TopicCategory)
├── services/         # Business logic (topic_selector, tech_researcher, post_writer)
├── clients/          # External API clients (LLM, WebSearcher)
└── utils/            # Utility functions (slug, retry)
```

## Required Environment Variables

- `OPENROUTER_API_KEY` - Your OpenRouter API key (required)
- `TAVILY_API_KEY` or `SERPER_API_KEY` - Web search API key (one required)
- `SLACK_WEBHOOK_URL` - Slack webhook URL for notifications (optional)

## Topic Categories

- **YOLO** - YOLOv11, LEAF-YOLO, Drone-YOLO, TensorRT optimization
- **Edge AI** - Jetson Nano, on-device ML, battery trade-offs
- **Image Recognition** - CNN, ResNet, object tracking
- **GPS/Navigation** - IMU, autonomous navigation, waypoints
- **Sensors** - LiDAR, thermal imaging, multi-sensor fusion
- **Swarm Intelligence** - Multi-drone coordination, task allocation
- **Counter-UAS** - Detection, jamming, interceptors

## Output Format

Posts are exported to `output/drone-posts/` in this format:
- Filename: `YYYYMMDD_slug-title.md`
- Content: Title, Date, Category, Language, Tags, and Markdown body with References

## Language Support

The `--lang` option supports:
- `en` - English
- `zh-TW` - Traditional Chinese (繁體中文)

Default language is configured in `.env` via `LANGUAGE` variable.
