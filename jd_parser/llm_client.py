from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"


def ask_claude(prompt: str, max_tokens: int = 512) -> str:
    """向 Claude 发送提示词并返回文本回复。"""
    message = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    print(f"[token] 输入 {message.usage.input_tokens}，输出 {message.usage.output_tokens}")
    if message.stop_reason == "max_tokens":
        print("警告：输出文本可能被截断")
    for block in message.content:
        if block.type == "text":
            return block.text
    raise ValueError("Claude 的回复中没有文本内容")


if __name__ == "__main__":
    jd_text = """
    Software Engineer Intern (Summer 2027)
    Location: Seattle, WA (Hybrid - 3 days/week in office)
    Team: Core Cloud Infrastructure & Distributed Storage
    Duration: 12 Weeks (May 2027 – August 2027)

    About the Role:
    We are looking for motivated Software Engineering Interns to join our Core Cloud Infrastructure team for Summer 2027. You will work alongside senior engineers to design, implement, and optimize high-throughput, low-latency distributed storage services that power millions of requests per second.

    Responsibilities:
    - Design, develop, test, and deploy scalable backend services in C++, Go, or Python.
    - Collaborate with cross-functional teams to debug performance bottlenecks and improve system reliability.
    - Write clean, maintainable, and well-tested code, participating actively in code reviews and design discussions.
    - Build automated monitoring, alerting, and benchmarking tools for distributed pipelines.

    Basic Qualifications:
    - Currently enrolled in a Bachelor's or Master's degree program in Computer Science, Computer Engineering, or a related technical field, with an expected graduation date between December 2027 and June 2028.
    - Strong foundation in data structures, algorithms, operating systems, and object-oriented design.
    - Proficiency in at least one general-purpose programming language such as C++, Java, Python, or Go.
    - Experience with Unix/Linux environments and version control systems (Git).

    Preferred Qualifications:
    - Prior software engineering internship experience or open-source contributions.
    - Familiarity with distributed systems, multithreading/concurrency, networking protocols (TCP/IP, gRPC), or database internals.
    - Experience with cloud platforms (AWS, GCP, or Azure), Docker, and Kubernetes.
    - Knowledge of LLM tooling, evaluation pipelines, or vector databases is a plus.

    Compensation & Benefits:
    - Base Pay: $52.00 – $60.00 / hour (based on academic level and location).
    - Housing Stipend: $2,500 / month corporate housing allowance or relocation assistance.
    - Eligible for F-1 CPT/OPT work authorization; future H-1B sponsorship available for full-time return offers.

    Equal Opportunity Statement:
    We are an equal opportunity employer and value diversity at our company. We do not discriminate on the basis of race, religion, color, national origin, gender, sexual orientation, age, marital status, veteran status, or disability status.
    """
    prompt = f"用三句话总结下面这个岗位的要求：\n\n{jd_text}"
    try:
        summary = ask_claude(prompt)
        print(summary)
    except anthropic.AuthenticationError:
        print("认证失败：请检查 .env 中的 ANTHROPIC_API_KEY")
    except anthropic.RateLimitError:
        print("请求过于频繁，触发限流")
    except anthropic.APIConnectionError:
        print("网络连接失败，请检查网络")
    except anthropic.APIStatusError as e:
        print(f"API 返回异常状态码 {e.status_code}: {e.message}")
