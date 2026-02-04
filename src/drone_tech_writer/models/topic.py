"""Tech topic data model for drone technology posts."""

from dataclasses import dataclass, field
from enum import StrEnum

from drone_tech_writer.config import Language


class TopicCategory(StrEnum):
    """Categories of drone technology topics."""

    YOLO = "YOLO"
    EDGE_AI = "Edge AI"
    IMAGE_RECOGNITION = "Image Recognition"
    GPS_NAVIGATION = "GPS/Navigation"
    SENSORS = "Sensors"
    SWARM_INTELLIGENCE = "Swarm Intelligence"
    COUNTER_UAS = "Counter-UAS"
    PHASED_ARRAY_RADAR = "Phased Array Radar (PAR)"
    ANTI_DRONE = "Anti-Drone"

    @classmethod
    def get_description(cls, category: "TopicCategory", language: Language = Language.EN) -> str:
        """Get a description of the category for prompts.

        Args:
            category: The topic category
            language: Output language

        Returns:
            Description string
        """
        descriptions = {
            cls.YOLO: {
                Language.EN: "YOLO object detection models (YOLOv11, LEAF-YOLO, Drone-YOLO, TensorRT optimization)",
                Language.ZH_TW: "YOLO物件偵測模型（YOLOv11、LEAF-YOLO、Drone-YOLO、TensorRT優化）",
            },
            cls.EDGE_AI: {
                Language.EN: "Edge AI computing (Jetson Nano, on-device ML, battery/performance trade-offs)",
                Language.ZH_TW: "邊緣AI運算（Jetson Nano、裝置端機器學習、電池與效能權衡）",
            },
            cls.IMAGE_RECOGNITION: {
                Language.EN: "Image recognition (CNN, ResNet, object tracking, visual processing)",
                Language.ZH_TW: "影像識別（CNN、ResNet、物件追蹤、視覺處理）",
            },
            cls.GPS_NAVIGATION: {
                Language.EN: "GPS and navigation (IMU, autonomous navigation, waypoints, RTK positioning)",
                Language.ZH_TW: "GPS與導航（IMU、自主導航、航點規劃、RTK定位）",
            },
            cls.SENSORS: {
                Language.EN: "Sensors (LiDAR, thermal imaging, multi-sensor fusion, depth cameras)",
                Language.ZH_TW: "感測器（LiDAR、熱成像、多感測器融合、深度相機）",
            },
            cls.SWARM_INTELLIGENCE: {
                Language.EN: "Swarm intelligence (multi-drone coordination, task allocation, formation control)",
                Language.ZH_TW: "群集智慧（多無人機協作、任務分配、編隊控制）",
            },
            cls.COUNTER_UAS: {
                Language.EN: "Counter-UAS technology (detection, jamming, interceptors, threat assessment)",
                Language.ZH_TW: "反無人機技術（偵測、干擾、攔截器、威脅評估）",
            },
            cls.PHASED_ARRAY_RADAR: {
                Language.EN: "Phased array radar (PAR) (beamforming, synthetic aperture radar, multi-static radar)",
                Language.ZH_TW: "相陣列雷達（PAR）（波束形成、合成孔徑雷達、多靜態雷達）",
            },
            cls.ANTI_DRONE: {
                Language.EN: (
                    "Anti-drone technology (radar jamming, drone jammer, drone interceptor, drone threat assessment)"
                ),
                Language.ZH_TW: "反無人機技術（雷達干擾、無人機干擾器、無人機攔截器、無人機威脅評估）",
            },
        }
        return descriptions.get(category, {}).get(language, category.value)

    @classmethod
    def list_all(cls, language: Language = Language.EN) -> list[tuple[str, str]]:
        """List all categories with descriptions.

        Args:
            language: Output language

        Returns:
            List of (category_value, description) tuples
        """
        return [(cat.value, cls.get_description(cat, language)) for cat in cls]


@dataclass
class Reference:
    """A reference source for the topic."""

    title: str
    url: str
    source: str = ""  # e.g., "arXiv", "IEEE", "GitHub"


@dataclass
class ImageRef:
    """An image reference with caption."""

    url: str
    caption: str


@dataclass
class TechTopic:
    """A drone technology topic with research materials."""

    category: TopicCategory
    title: str
    summary: str
    key_concepts: list[str] = field(default_factory=list)
    recent_developments: list[str] = field(default_factory=list)
    references: list[Reference] = field(default_factory=list)
    images: list[ImageRef] = field(default_factory=list)
    language: Language = Language.EN

    def to_prompt_context(self) -> str:
        """Convert topic to a string context for LLM prompts.

        Returns:
            Formatted string with topic details
        """
        concepts = "\n".join(f"- {c}" for c in self.key_concepts) if self.key_concepts else "None gathered yet"
        developments = (
            "\n".join(f"- {d}" for d in self.recent_developments) if self.recent_developments else "None gathered yet"
        )
        refs = (
            "\n".join(f"- [{r.title}]({r.url}) ({r.source})" for r in self.references)
            if self.references
            else "None gathered yet"
        )

        return f"""Topic: {self.title}
Category: {self.category.value}
Language: {self.language.value}

Summary:
{self.summary}

Key Concepts:
{concepts}

Recent Developments:
{developments}

References:
{refs}"""
