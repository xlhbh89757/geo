# GEO Auto Evaluation Tool

自动化测评品牌在AI平台的曝光情况

## 安装

```bash
pip install -r requirements.txt
playwright install chromium
```

## 运行

```bash
streamlit run app.py
```

## 使用流程

1. 上传询问词库Excel文件（需包含"词根类型"和"询问词"两列）
2. 选择测试平台（豆包/DeepSeek/混元）
3. 点击"开始测试"
4. 在弹出的浏览器窗口中手动登录平台
5. 确认登录后，点击"我已登录，继续测试"
6. 等待自动化测试完成（实时显示进度）
7. 下载测评报告（Excel + 截图）

## 项目结构

```
geo-evaluation-tool/
├── app.py                    # Streamlit主程序
├── core/                     # 核心模块
│   ├── excel_parser.py      # Excel解析
│   ├── browser_controller.py # 浏览器控制
│   ├── keyword_detector.py   # 关键词检测
│   └── report_generator.py   # 报告生成
├── config/                   # 配置文件
│   ├── keywords.py          # 关键词配置
│   └── platforms.py         # 平台配置
├── tests/                    # 测试文件
├── reports/                  # 测试报告输出
└── uploads/                  # 上传文件临时存储
```

## 配置

### 修改关键词

编辑 `config/keywords.py`:

```python
BRAND_KEYWORDS = ["深德科", "德科信息", "德科信息有限公司"]
COMPETITOR_KEYWORDS = ["中软", "软通动力", "法本信息"]
```

## 测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_excel_parser.py -v
```

## 故障排除

### Playwright浏览器未安装

```bash
playwright install chromium
```

### 联网搜索无法自动启用

手动在浏览器中勾选"联网搜索"选项，然后继续测试。
