import json

import anthropic
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from jd_parser import extractor, llm_extractor
from jd_parser.models import JobInfo

app = FastAPI()


class ParseRequest(BaseModel):
    allow_fallback: bool = Field(default=True)
    jd_text: str = Field(..., description="职位描述文本", min_length=1)
    parser: str = Field(default="regex", description="解析器类型：regex 或 llm")


class ParseResponse(BaseModel):
    job: JobInfo
    parser_used: str
    fallback: bool


@app.get("/")
def root() -> dict:
    return {"message": "JD Parser API 正在运行"}


@app.get("/health")
def get_health() -> dict:
    return {"status": "ok"}


@app.post("/parse")
def post_parse(req: ParseRequest) -> ParseResponse:
    parser = req.parser.lower()
    if parser not in ("regex", "llm"):
        raise HTTPException(
            status_code=400,
            detail=f"不支持的解析器: {req.parser}，请传入 regex 或 llm",
        )

    try:
        if parser == "llm":
            job = llm_extractor.parse_jd_with_llm(req.jd_text)
        else:
            job = extractor.parse_jd_with_regex(req.jd_text)
        return ParseResponse(job=job, parser_used=parser, fallback=False)

    except (anthropic.APIError, json.JSONDecodeError) as e:
        if not req.allow_fallback:
            raise HTTPException(status_code=502, detail="大模型解析失败")
        print(f"[警告] 大模型解析失败，降级为正则解析：{e}")
        job = extractor.parse_jd_with_regex(req.jd_text)
        return ParseResponse(job=job, parser_used="regex", fallback=True)
