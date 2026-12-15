import json

import anthropic
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from jd_parser import extractor, llm_extractor
from jd_parser.models import JobInfo

app = FastAPI()


class ParseRequest(BaseModel):
    jd_text: str = Field(..., description="职位描述文本", min_length=1)
    parser: str = Field(default="regex", description="解析器类型：regex 或 llm")


@app.get("/")
def root() -> dict:
    return {"message": "JD Parser API 正在运行"}


@app.get("/health")
def get_health() -> dict:
    return {"status": "ok"}


@app.post("/parse")
def post_parse(req: ParseRequest) -> JobInfo:
    parser = req.parser.lower()
    if parser != "llm" and parser != "regex":
        raise HTTPException(
            status_code=400,
            detail=f"不支持的解析器: {req.parser}，请传入 regex 或 llm",
        )

    try:
        if parser == "llm":
            jobinfo: JobInfo = llm_extractor.parse_jd_with_llm(req.jd_text)
        else:
            jobinfo: JobInfo = extractor.parse_jd_with_regex(req.jd_text)
        return jobinfo

    except anthropic.APIError:
        raise HTTPException(status_code=502, detail="claude api出问题")

    except json.JSONDecodeError:
        raise HTTPException(status_code=502, detail="claude返回json格式出问题")
