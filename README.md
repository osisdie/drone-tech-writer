# Drone Tech Writer

AI-powered daily drone technology post writer using LLMs and web research.

## Features

- 🚁 **Topic Categories**: YOLO, Edge AI, Image Recognition, GPS/Navigation, Sensors, Swarm Intelligence, Counter-UAS
- 🔍 **Web Research**: Automated research using Tavily or Serper APIs
- 🤖 **LLM Generation**: Professional tech posts via OpenRouter (Claude, GPT-4, Llama, etc.)
- 🌐 **Bilingual**: Supports English and Traditional Chinese (繁體中文)
- 📢 **Notifications**: Optional Slack integration

## Installation

```bash
# Clone the repository
git clone https://github.com/your-org/ai-drone-tech.git
cd ai-drone-tech

# Install in development mode
pip install -e ".[dev]"

# Copy and configure environment
cp .env.example .env
# Edit .env with your API keys
```

## Configuration

Required environment variables:

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENROUTER_API_KEY` | OpenRouter API key for LLM access | Yes |
| `TAVILY_API_KEY` | Tavily API key for web search | One of these |
| `SERPER_API_KEY` | Serper API key for web search | is required |
| `LANGUAGE` | Default language (`en` or `zh-TW`) | No (default: `zh-TW`) |
| `SLACK_WEBHOOK_URL` | Slack webhook for notifications | No |

## Usage

### Generate a Post

```bash
# Generate with random category (default language)
drone-writer generate

# Generate in English
drone-writer generate --lang en

# Generate for specific category
drone-writer generate --category "Edge AI" --lang zh-TW

# Generate for specific topic
drone-writer generate --topic "YOLOv11 on Jetson Nano" --dry-run

# Preview without saving
drone-writer generate --dry-run
```

### List Categories

```bash
drone-writer topics
```

### Show Configuration

```bash
drone-writer config
```

## Topic Categories

| Category | Description |
|----------|-------------|
| YOLO | YOLOv11, LEAF-YOLO, Drone-YOLO, TensorRT optimization |
| Edge AI | Jetson Nano, on-device ML, battery/performance trade-offs |
| Image Recognition | CNN, ResNet, object tracking, visual processing |
| GPS/Navigation | IMU, autonomous navigation, waypoints, RTK positioning |
| Sensors | LiDAR, thermal imaging, multi-sensor fusion, depth cameras |
| Swarm Intelligence | Multi-drone coordination, task allocation, formation control |
| Counter-UAS | Detection, jamming, interceptors, threat assessment |

## Output Format

Posts are saved to `output/drone-posts/` with filename format `YYYYMMDD_slug-title.md`.

Example output structure:

```
# Title
`YOLOv11邊緣部署：無人機即時物件偵測的突破`

# Date
`2025-01-15`

# Category
`YOLO`

# Language
`zh-TW`

# Tags
- #YOLO
- #EdgeAI
- #無人機

# Content
```md
**References**

*   [YOLOv11 Release Notes](https://github.com/ultralytics/ultralytics) (GitHub)

[Post content here...]
```
```

## Development

```bash
# Run tests
pytest tests/ -v

# Lint code
ruff check .

# Format code
ruff format .
```

## License

MIT
