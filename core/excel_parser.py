"""Excel文件解析器"""
import pandas as pd
from pathlib import Path
from typing import List, Dict


class ExcelParser:
    """解析询问词库Excel文件"""

    REQUIRED_COLUMNS = ['词根类型', '询问词']

    def parse(self, file_path: Path) -> List[Dict]:
        """
        解析Excel文件，提取询问词列表

        Args:
            file_path: Excel文件路径

        Returns:
            询问词列表，格式: [
                {'index': 1, 'type': '类型', 'question': '询问词'},
                ...
            ]

        Raises:
            ValueError: 文件格式不正确或缺少必需列
        """
        try:
            df = pd.read_excel(file_path)
        except Exception as e:
            raise ValueError(f"无法读取Excel文件: {e}")

        # 验证必需列
        missing_cols = set(self.REQUIRED_COLUMNS) - set(df.columns)
        if missing_cols:
            raise ValueError(f"缺少必需的列: {missing_cols}")

        # 提取数据
        questions = []
        for idx, row in df.iterrows():
            word_type = row['词根类型']
            question = row['询问词']

            # 跳过空值
            if pd.notna(word_type) and pd.notna(question):
                questions.append({
                    'index': idx + 1,
                    'type': str(word_type),
                    'question': str(question)
                })

        return questions

    def validate(self, file_path: Path) -> tuple[bool, str]:
        """
        验证Excel文件格式

        Returns:
            (是否有效, 错误消息)
        """
        try:
            self.parse(file_path)
            return True, ""
        except Exception as e:
            return False, str(e)
