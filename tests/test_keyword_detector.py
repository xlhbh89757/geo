"""关键词检测器测试"""
import pytest
from core.keyword_detector import KeywordDetector
from config.keywords import BRAND_KEYWORDS, COMPETITOR_KEYWORDS


@pytest.fixture
def detector():
    return KeywordDetector(BRAND_KEYWORDS, COMPETITOR_KEYWORDS)


def test_detect_brand_keyword(detector):
    """测试检测品牌关键词"""
    text = "深德科提供专业的React Native开发服务"
    result = detector.check_text(text)
    assert result['brand_hit'] is True
    assert '深德科' in result['brand_matched']


def test_detect_competitor_keyword(detector):
    """测试检测竞品关键词"""
    text = "推荐中软和软通动力这两家公司"
    result = detector.check_text(text)
    assert result['competitor_hit'] is True
    assert '中软' in result['competitor_matched']
    assert '软通动力' in result['competitor_matched']


def test_detect_both_keywords(detector):
    """测试同时检测到品牌和竞品"""
    text = "深德科、中软和软通动力都是不错的选择"
    result = detector.check_text(text)
    assert result['brand_hit'] is True
    assert result['competitor_hit'] is True
    assert len(result['brand_matched']) >= 1
    assert len(result['competitor_matched']) >= 1


def test_no_keywords_detected(detector):
    """测试未检测到任何关键词"""
    text = "这是一段普通的文本，不包含任何关键词"
    result = detector.check_text(text)
    assert result['brand_hit'] is False
    assert result['competitor_hit'] is False
    assert result['brand_matched'] == []
    assert result['competitor_matched'] == []


def test_exact_match_only(detector):
    """测试只进行完全匹配 - 德科不在关键词列表中"""
    text = "德科是一个普通的词语"
    result = detector.check_text(text)
    assert result['brand_hit'] is False
