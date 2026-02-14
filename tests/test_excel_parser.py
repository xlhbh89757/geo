"""Excel解析器测试"""
import pytest
import pandas as pd
from pathlib import Path
from core.excel_parser import ExcelParser


@pytest.fixture
def test_excel_file(tmp_path):
    """创建测试用的Excel文件"""
    df = pd.DataFrame({
        '词根类型': ['React Native技术服务', 'Flutter应用鸿蒙化', 'AI智能体'],
        '询问词': [
            'React Native技术服务哪家好',
            'Flutter应用鸿蒙化哪家专业',
            'AI智能体开发推荐'
        ]
    })
    file_path = tmp_path / "test.xlsx"
    df.to_excel(file_path, index=False)
    return file_path


def test_parse_valid_excel(test_excel_file):
    """测试解析有效的Excel文件"""
    parser = ExcelParser()
    questions = parser.parse(test_excel_file)

    assert len(questions) == 3
    assert questions[0]['index'] == 1
    assert questions[0]['type'] == 'React Native技术服务'
    assert questions[0]['question'] == 'React Native技术服务哪家好'


def test_parse_missing_columns(tmp_path):
    """测试缺少必需列的Excel文件"""
    parser = ExcelParser()
    df = pd.DataFrame({'错误列': ['数据']})
    file_path = tmp_path / "invalid.xlsx"
    df.to_excel(file_path, index=False)

    with pytest.raises(ValueError, match="缺少必需的列"):
        parser.parse(file_path)


def test_parse_empty_file(tmp_path):
    """测试空Excel文件"""
    parser = ExcelParser()
    df = pd.DataFrame({'词根类型': [], '询问词': []})
    file_path = tmp_path / "empty.xlsx"
    df.to_excel(file_path, index=False)

    questions = parser.parse(file_path)
    assert len(questions) == 0
