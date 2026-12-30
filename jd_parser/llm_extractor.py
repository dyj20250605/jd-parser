import json
import re
from pathlib import Path
from jd_parser.llm_client import ask_claude
from jd_parser.models import JobInfo
import jd_parser.extractor


def build_prompt(jd_text: str) -> str:
    """把 JD 原文拼成发给 Claude 的完整 prompt。"""
    return f"""你是一个招聘信息解析器。请从下面的岗位描述（JD）中提取信息。
只输出一个 JSON 对象，不要输出任何解释文字，不要用 ``` 包裹。

提取规则：
- 岗位要求的技能，和优先考虑的技能，都要提取。
- JD 明确说不要求的技能不要提取，比如"对 Python 没有太大要求"，就不要提取 Python。

JSON 格式如下：
{{
  "title": "岗位名称，字符串",
  "skills": ["技能1", "技能2"],
  "years_required": 要求的最少工作年限，整数；JD 中没有提到则为 null
}}

岗位描述：
{jd_text}
"""


def parse_jd_with_llm(jd_text: str) -> JobInfo:
    """用 Claude 解析 JD 文本，返回 JobInfo。

    如果 Claude 返回的不是合法 JSON，会抛出 json.JSONDecodeError。
    """
    prompt = build_prompt(jd_text)
    reply = ask_claude(prompt)
    data = json.loads(reply)
    return JobInfo(
        title=data.get("title", "未知岗位"),
        skills=data.get("skills", []),
        years_required=data.get("years_required"),
    )


if __name__ == "__main__":
    jd_text = """
    岗位名称：后端开发实习生
    要求熟悉 Java 和 MySQL。
    有 Redis 经验者优先。
    对 Python 没有太大要求。
    """
    print(parse_jd_with_llm(jd_text).skills)
