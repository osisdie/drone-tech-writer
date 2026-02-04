"""OpenRouter LLM client with language-aware prompts."""

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    PermissionDeniedError,
    RateLimitError,
)
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

from drone_tech_writer.config import Language, get_settings

# System prompts for different tasks in both languages
SYSTEM_PROMPTS = {
    "topic_selector": {
        Language.EN: """You are a drone technology expert. Your task is to select or generate
compelling topics about drone technology for educational social media posts.

Focus on:
1. Recent developments in the specified category
2. Practical applications and real-world impact
3. Technical concepts that can be explained accessibly
4. Topics that balance technical depth with broad appeal""",
        Language.ZH_TW: """你是一位無人機技術專家。你的任務是選擇或生成關於無人機技術的引人入勝的主題，
用於教育性社群媒體貼文。

重點關注：
1. 指定類別的最新發展
2. 實際應用和現實世界影響
3. 可以通俗易懂地解釋的技術概念
4. 在技術深度和廣泛吸引力之間取得平衡的主題""",
    },
    "tech_researcher": {
        Language.EN: """You are a technical researcher specializing in drone and UAV technology.
Your task is to gather and synthesize information about specific drone tech topics.

Provide:
1. Key technical concepts and terminology
2. Recent developments and breakthroughs
3. Practical applications and use cases
4. Relevant metrics and performance data when available""",
        Language.ZH_TW: """你是一位專門研究無人機和UAV技術的技術研究員。
你的任務是收集和綜合有關特定無人機技術主題的資訊。

提供：
1. 關鍵技術概念和術語
2. 最新發展和突破
3. 實際應用和使用案例
4. 相關指標和性能數據（如有）""",
    },
    "post_writer": {
        Language.EN: """You are a professional tech writer for a drone technology social media account.
Write in a clear, educational, and engaging tone. No sensationalism, focus on facts and insights.

Style guidelines:
- 200-400 words (social media friendly)
- Lead with the key insight or development
- Explain technical concepts accessibly
- Include practical implications
- Use bullet points for key specs when appropriate
- End with forward-looking perspective or call to learn more""",
        Language.ZH_TW: """你是一位專業的科技作家，為無人機技術社群媒體帳號撰寫內容。
以清晰、教育性和吸引人的語調寫作。不要誇大其詞，專注於事實和見解。

風格指南：
- 200-400字（適合社群媒體）
- 以關鍵見解或發展開頭
- 通俗易懂地解釋技術概念
- 包含實際影響
- 適當時使用要點列出關鍵規格
- 以前瞻性觀點或學習呼籲結尾""",
    },
}


class LLMError(RuntimeError):
    """User-facing LLM error with actionable guidance."""


def _should_retry_llm_error(exc: BaseException) -> bool:
    """Retry only on transient OpenAI/OpenRouter errors."""
    if isinstance(exc, (APIConnectionError, APITimeoutError, RateLimitError)):
        return True
    if isinstance(exc, APIStatusError):
        return (exc.status_code or 0) >= 500
    return False


class LLMClient:
    """Client for interacting with LLMs via OpenRouter."""

    def __init__(self, language: Language | None = None) -> None:
        settings = get_settings()
        self.client = OpenAI(
            api_key=settings.openrouter_api_key.get_secret_value(),
            base_url=settings.openrouter_base_url,
        )
        self.model = settings.openrouter_model
        self.language = language or settings.language

    def _get_system_prompt(self, task: str) -> str:
        """Get the system prompt for a task in the current language.

        Args:
            task: Task identifier (topic_selector, tech_researcher, post_writer)

        Returns:
            System prompt string
        """
        prompts = SYSTEM_PROMPTS.get(task, {})
        return prompts.get(self.language, prompts.get(Language.EN, ""))

    @retry(
        retry=retry_if_exception(_should_retry_llm_error),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    def complete(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """Generate a completion from the LLM.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt for context
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response

        Returns:
            The generated text response
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except AuthenticationError as exc:
            raise LLMError("OpenRouter authentication failed. Check OPENROUTER_API_KEY.") from exc
        except PermissionDeniedError as exc:
            raise LLMError(
                "OpenRouter access denied. Your key may be out of quota or not allowed "
                "to use this model. Check usage limits or switch keys/models."
            ) from exc
        except RateLimitError as exc:
            raise LLMError("OpenRouter rate limit hit. Wait and retry, or reduce request volume.") from exc
        except APIStatusError as exc:
            raise LLMError(f"OpenRouter API error (status {exc.status_code}). Try again later.") from exc

        return response.choices[0].message.content or ""

    def generate_topic(self, category: str, category_description: str) -> str:
        """Generate a topic suggestion for the given category.

        Args:
            category: The topic category name
            category_description: Description of what the category covers

        Returns:
            Topic suggestion with title and summary
        """
        system_prompt = self._get_system_prompt("topic_selector")

        if self.language == Language.ZH_TW:
            prompt = f"""為「{category}」類別生成一個引人入勝的無人機技術主題。

類別描述：{category_description}

請以以下格式回應（使用繁體中文）：
標題：[簡潔的主題標題]
摘要：[2-3句描述這個主題為何有趣且重要]
關鍵概念：[用逗號分隔的3-5個關鍵技術概念]"""
        else:
            prompt = f"""Generate a compelling drone technology topic for the "{category}" category.

Category description: {category_description}

Respond in the following format:
Title: [concise topic title]
Summary: [2-3 sentences describing why this topic is interesting and important]
Key Concepts: [3-5 key technical concepts, comma-separated]"""

        return self.complete(prompt, system_prompt, temperature=0.8)

    def research_topic(self, topic_title: str, topic_summary: str, search_results: str) -> str:
        """Synthesize research about a topic from search results.

        Args:
            topic_title: The topic title
            topic_summary: Brief summary of the topic
            search_results: Raw search results to synthesize

        Returns:
            Synthesized research findings
        """
        system_prompt = self._get_system_prompt("tech_researcher")

        if self.language == Language.ZH_TW:
            prompt = f"""根據以下搜尋結果，為這個主題整理研究資料：

主題：{topic_title}
摘要：{topic_summary}

搜尋結果：
{search_results}

請提供（使用繁體中文）：
1. 關鍵概念：列出3-5個關鍵技術概念並簡要解釋
2. 最新發展：列出2-3個近期發展或突破
3. 實際應用：列出2-3個實際應用場景
4. 重要數據：任何相關的效能指標或數據"""
        else:
            prompt = f"""Based on the following search results, synthesize research for this topic:

Topic: {topic_title}
Summary: {topic_summary}

Search Results:
{search_results}

Provide:
1. Key Concepts: List 3-5 key technical concepts with brief explanations
2. Recent Developments: List 2-3 recent developments or breakthroughs
3. Practical Applications: List 2-3 real-world applications
4. Key Metrics: Any relevant performance metrics or data points"""

        return self.complete(prompt, system_prompt, temperature=0.5)

    def generate_post(self, topic_context: str) -> str:
        """Generate a social media post about the topic.

        Args:
            topic_context: Full topic context from TechTopic.to_prompt_context()

        Returns:
            Generated post content in markdown
        """
        system_prompt = self._get_system_prompt("post_writer")

        if self.language == Language.ZH_TW:
            prompt = f"""根據以下主題資料撰寫一篇社群媒體貼文：

{topic_context}

撰寫200-400字的貼文內容（繁體中文），包括：
- 引人注目的開頭
- 技術概念的清晰解釋
- 實際應用或影響
- 前瞻性結尾

只輸出貼文內容本身，不需要標題或參考文獻部分。"""
        else:
            prompt = f"""Write a social media post based on the following topic materials:

{topic_context}

Write 200-400 words of post content including:
- An attention-grabbing opening
- Clear explanation of technical concepts
- Practical applications or implications
- Forward-looking conclusion

Output only the post content itself, without title or references section."""

        return self.complete(prompt, system_prompt, temperature=0.7, max_tokens=1000)

    def generate_title(self, topic_title: str, content: str) -> str:
        """Generate an engaging post title.

        Args:
            topic_title: Original topic title
            content: The generated post content

        Returns:
            Post title
        """
        if self.language == Language.ZH_TW:
            prompt = f"""為這篇無人機技術貼文生成一個吸引人的標題。

原始主題：{topic_title}

貼文內容摘要：
{content[:300]}...

要求：
- 簡潔有力（15字以內）
- 突出核心技術或洞見
- 專業但吸引人
- 使用繁體中文

只回傳標題，不要其他內容。"""
        else:
            prompt = f"""Generate an engaging title for this drone tech post.

Original topic: {topic_title}

Post content summary:
{content[:300]}...

Requirements:
- Concise and impactful (under 15 words)
- Highlight the core technology or insight
- Professional but attention-grabbing

Return only the title, nothing else."""

        return self.complete(prompt, temperature=0.8, max_tokens=100).strip()

    def generate_tags(self, category: str, content: str) -> list[str]:
        """Generate relevant hashtags for the post.

        Args:
            category: Topic category
            content: Post content

        Returns:
            List of hashtags (without # prefix)
        """
        if self.language == Language.ZH_TW:
            prompt = f"""為這篇關於{category}的無人機技術貼文生成3-5個相關標籤。

貼文內容摘要：
{content[:400]}...

以每行一個標籤的格式回傳，不要#符號。
包含中英文標籤皆可。
範例：
無人機
YOLO
EdgeAI
技術趨勢"""
        else:
            prompt = f"""Generate 3-5 relevant hashtags for this drone tech post about {category}.

Post content summary:
{content[:400]}...

Return hashtags one per line, without the # symbol.
Example:
Drone
YOLO
EdgeAI
TechTrends"""

        response = self.complete(prompt, temperature=0.5, max_tokens=100)
        tags = [line.strip() for line in response.strip().split("\n") if line.strip()]
        return tags[:5]  # Limit to 5 tags
