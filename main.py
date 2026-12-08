import json
import os
from dataclasses import asdict

import anthropic

from jd_parser.extractor import parse_jd_with_regex
from jd_parser.io_utils import read_text, save_json
from jd_parser.llm_extractor import parse_jd_with_llm


def main() -> None:
    path = os.environ.get("JD_FILE", "jd.txt")
    parser = os.environ.get("PARSER", "regex").lower()
    if parser not in ("regex", "llm"):
        print(f"未知的 PARSER：{parser}，可选值为 regex 或 llm")
        return

    try:
        text = read_text(path)
    except FileNotFoundError:
        print(f"找不到 {path}，请先把 JD 文本放到项目根目录")
        return

    try:
        if parser == "llm":
            job = parse_jd_with_llm(text)
        else:
            job = parse_jd_with_regex(text)
    except anthropic.APIError as e:
        print(f"调用 Claude 失败：{e}")
        return
    except json.JSONDecodeError:
        print("Claude 返回的不是合法 JSON，请重试")
        return

    print(f"[解析方式] {parser}")
    print(job.summary())
    save_json(asdict(job), "output.json")
    print("已保存到 output.json")


if __name__ == "__main__":
    main()
