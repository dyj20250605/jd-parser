# JD Parser

将招聘 JD 文本解析为结构化数据（岗位名称、技能、经验年限），支持正则和大模型（Claude API）两种解析方式。

## 安装

```bash
git clone https://github.com/dyj20250605/jd-parser.git
cd jd-parser
python -m venv .venv
source .venv/Scripts/activate    # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

使用大模型解析需要在项目根目录创建 `.env`：

```
ANTHROPIC_API_KEY=your_api_key
```

## 使用

```bash
python main.py                                # 正则解析 jd.txt
PARSER=llm python main.py                     # 大模型解析
JD_FILE=other.txt PARSER=llm python main.py   # 指定 JD 文件
```

| 环境变量 | 说明 | 默认值 |
|---|---|---|
| `JD_FILE` | JD 文件路径 | `jd.txt` |
| `PARSER` | `regex` 或 `llm` | `regex` |

结果输出到终端并保存为 `output.json`：

```json
{
  "title": "Python 后端开发工程师",
  "skills": ["Python", "FastAPI", "Django", "MySQL", "Redis", "Docker", "Git", "Linux", "RAG", "Agent"],
  "years_required": 3
}
```

## 项目结构

```
├── main.py               # 入口
└── jd_parser/
    ├── models.py         # JobInfo 数据结构
    ├── io_utils.py       # 文件读写
    ├── extractor.py      # 正则解析
    ├── llm_client.py     # Claude API 调用
    └── llm_extractor.py  # 大模型解析
```

## 技术栈

Python 3.10+ · Anthropic SDK · python-dotenv
