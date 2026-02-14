"""集成测试 - 使用少量数据测试完整流程"""
import pytest
from pathlib import Path
import pandas as pd

from core.excel_parser import ExcelParser
from core.keyword_detector import KeywordDetector
from core.report_generator import ReportGenerator
from config.keywords import BRAND_KEYWORDS, COMPETITOR_KEYWORDS


def test_end_to_end_flow(tmp_path):
    """端到端测试完整流程（不包含浏览器自动化）"""

    # 1. 创建测试Excel
    test_data = pd.DataFrame({
        '词根类型': ['React Native技术服务', 'Flutter应用鸿蒙化'],
        '询问词': [
            'React Native技术服务哪家好',
            'Flutter应用鸿蒙化哪家专业'
        ]
    })
    excel_path = tmp_path / 'test.xlsx'
    test_data.to_excel(excel_path, index=False)

    # 2. 解析Excel
    parser = ExcelParser()
    questions = parser.parse(excel_path)
    assert len(questions) == 2

    # 3. 模拟测试结果
    detector = KeywordDetector(BRAND_KEYWORDS, COMPETITOR_KEYWORDS)

    mock_responses = [
        "深德科提供专业的React Native开发服务",
        "推荐中软和软通动力这两家公司"
    ]

    results = []
    for q, response in zip(questions, mock_responses):
        detection = detector.check_text(response)
        result = {
            **q,
            'doubao_brand_hit': detection['brand_hit'],
            'doubao_brand_matched': detection['brand_matched'],
            'doubao_competitor_hit': detection['competitor_hit'],
            'doubao_competitor_matched': detection['competitor_matched'],
            'screenshot': f'screenshots/doubao/{q["index"]}.png'
        }
        results.append(result)

    # 4. 生成报告
    report_dir = tmp_path / 'reports'
    generator = ReportGenerator(report_dir)
    report_path = generator.create_report(results, platform='doubao')

    assert report_path.exists()

    # 5. 验证报告内容
    df = pd.read_excel(report_path)
    assert len(df) == 3  # 2条数据 + 1条统计
    assert '是 (深德科)' in df.iloc[0]['doubao_品牌命中']
    assert '是 (中软, 软通动力)' in df.iloc[1]['doubao_竞品命中']

    # 6. 验证统计指标
    stats = generator.calculate_statistics(results, platform='doubao')
    assert stats['total'] == 2
    assert stats['brand_hits'] == 1
    assert stats['brand_hit_rate'] == 50.0
    assert stats['competitor_hits'] == 1
    assert stats['competitor_hit_rate'] == 50.0


def test_real_excel_parsing():
    """测试解析真实的询问词库文件"""
    real_file = Path('D:/claude/询问词库-整理版.xlsx')
    if not real_file.exists():
        pytest.skip("真实Excel文件不存在")

    parser = ExcelParser()
    questions = parser.parse(real_file)
    assert len(questions) == 221
    assert questions[0]['type'] == 'React Native技术服务'
    assert '询问' in questions[0]['question'] or len(questions[0]['question']) > 0
