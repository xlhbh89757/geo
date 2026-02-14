"""报告生成器"""
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict
import pandas as pd


class ReportGenerator:
    """生成测评报告"""

    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def create_report(self, results: List[Dict], platform: str = 'doubao') -> Path:
        """生成Excel报告"""
        report_data = []
        for result in results:
            row = {
                '序号': result['index'],
                '词根类型': result['type'],
                '询问词': result['question'],
                f'{platform}_品牌命中': '是' if result.get(f'{platform}_brand_hit') else '否',
                f'{platform}_竞品命中': '是' if result.get(f'{platform}_competitor_hit') else '否',
                '截图路径': result.get('screenshot', '')
            }

            # 添加命中的具体关键词
            if result.get(f'{platform}_brand_matched'):
                row[f'{platform}_品牌命中'] += f" ({', '.join(result[f'{platform}_brand_matched'])})"
            if result.get(f'{platform}_competitor_matched'):
                row[f'{platform}_竞品命中'] += f" ({', '.join(result[f'{platform}_competitor_matched'])})"

            report_data.append(row)

        df = pd.DataFrame(report_data)

        # 计算统计指标
        stats = self.calculate_statistics(results, platform)

        # 添加统计行
        stats_row = {
            '序号': '',
            '词根类型': '统计指标',
            '询问词': f"总询问数: {stats['total']}",
            f'{platform}_品牌命中': f"命中数: {stats['brand_hits']} ({stats['brand_hit_rate']:.1f}%)",
            f'{platform}_竞品命中': f"命中数: {stats['competitor_hits']} ({stats['competitor_hit_rate']:.1f}%)",
            '截图路径': ''
        }
        df = pd.concat([df, pd.DataFrame([stats_row])], ignore_index=True)

        # 保存Excel
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = self.output_dir / f'report_{timestamp}.xlsx'
        df.to_excel(report_path, index=False, engine='openpyxl')

        return report_path

    def calculate_statistics(self, results: List[Dict], platform: str) -> Dict:
        """计算统计指标"""
        total = len(results)
        brand_hits = sum(1 for r in results if r.get(f'{platform}_brand_hit'))
        competitor_hits = sum(1 for r in results if r.get(f'{platform}_competitor_hit'))

        return {
            'total': total,
            'brand_hits': brand_hits,
            'brand_hit_rate': (brand_hits / total * 100) if total > 0 else 0,
            'competitor_hits': competitor_hits,
            'competitor_hit_rate': (competitor_hits / total * 100) if total > 0 else 0
        }

    def save_metadata(self, info: Dict) -> Path:
        """保存测试元数据"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        metadata_path = self.output_dir / f'metadata_{timestamp}.json'

        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(info, f, ensure_ascii=False, indent=2)

        return metadata_path
