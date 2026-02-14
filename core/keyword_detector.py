"""关键词检测器"""
from typing import List, Dict, Tuple


class KeywordDetector:
    """检测文本中的品牌和竞品关键词"""

    def __init__(self, brand_keywords: List[str], competitor_keywords: List[str]):
        self.brand_keywords = brand_keywords
        self.competitor_keywords = competitor_keywords

    def detect_brand(self, text: str) -> Tuple[bool, List[str]]:
        """检测品牌关键词"""
        matched = []
        for keyword in self.brand_keywords:
            if keyword in text:
                matched.append(keyword)
        return len(matched) > 0, matched

    def detect_competitor(self, text: str) -> Tuple[bool, List[str]]:
        """检测竞品关键词"""
        matched = []
        for keyword in self.competitor_keywords:
            if keyword in text:
                matched.append(keyword)
        return len(matched) > 0, matched

    def check_text(self, text: str) -> Dict:
        """
        检测文本中的所有关键词

        Returns:
            {
                'brand_hit': bool,
                'brand_matched': List[str],
                'competitor_hit': bool,
                'competitor_matched': List[str]
            }
        """
        brand_hit, brand_matched = self.detect_brand(text)
        competitor_hit, competitor_matched = self.detect_competitor(text)
        return {
            'brand_hit': brand_hit,
            'brand_matched': brand_matched,
            'competitor_hit': competitor_hit,
            'competitor_matched': competitor_matched
        }
