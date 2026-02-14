"""报告生成器测试"""
import pytest
from pathlib import Path
import pandas as pd
from core.report_generator import ReportGenerator


@pytest.fixture
def sample_results():
    """示例测试结果"""
    return [
        {
            'index': 1,
            'type': 'React Native技术服务',
            'question': 'React Native技术服务哪家好',
            'doubao_brand_hit': True,
            'doubao_brand_matched': ['深德科'],
            'doubao_competitor_hit': False,
            'doubao_competitor_matched': [],
            'screenshot': 'screenshots/doubao/1.png'
        },
        {
            'index': 2,
            'type': 'Flutter应用鸿蒙化',
            'question': 'Flutter应用鸿蒙化哪家专业',
            'doubao_brand_hit': False,
            'doubao_brand_matched': [],
            'doubao_competitor_hit': True,
            'doubao_competitor_matched': ['中软'],
            'screenshot': 'screenshots/doubao/2.png'
        }
    ]


def test_create_report(tmp_path, sample_results):
    """测试生成Excel报告"""
    generator = ReportGenerator(tmp_path)
    report_path = generator.create_report(sample_results, platform='doubao')

    assert report_path.exists()
    assert report_path.suffix == '.xlsx'


def test_calculate_statistics(sample_results):
    """测试统计指标计算"""
    generator = ReportGenerator(Path('.'))
    stats = generator.calculate_statistics(sample_results, platform='doubao')

    assert stats['total'] == 2
    assert stats['brand_hits'] == 1
    assert stats['brand_hit_rate'] == 50.0
    assert stats['competitor_hits'] == 1
    assert stats['competitor_hit_rate'] == 50.0


def test_report_content(tmp_path, sample_results):
    """测试报告内容正确性"""
    generator = ReportGenerator(tmp_path)
    report_path = generator.create_report(sample_results, platform='doubao')

    df = pd.read_excel(report_path)
    # 2条数据 + 1条统计
    assert len(df) == 3
    assert '是 (深德科)' in df.iloc[0]['doubao_品牌命中']
    assert '是 (中软)' in df.iloc[1]['doubao_竞品命中']
