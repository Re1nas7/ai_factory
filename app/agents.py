import json
from dataclasses import dataclass
from typing import Dict, Any, Optional
from .llm_client import OpenAIClient
from .prompts import CODE_AGENT_SYSTEM, TEST_AGENT_SYSTEM

@dataclass
class AgentConfig:
    model_code: str
    model_test: str

def code_agent(client: OpenAIClient, cfg: AgentConfig, context: Dict[str, Any]) -> str:
    user = "上下文如下，请修复并输出git patch：\n" + json.dumps(context, ensure_ascii=False, indent=2)
    # 把 system 拼到 user 里（最通用做法，避免不同API参数差异）
    input_text = f"{CODE_AGENT_SYSTEM}\n\n{user}"
    return client.responses(model=cfg.model_code, input_text=input_text)

def test_agent_summarize(client: OpenAIClient, cfg: AgentConfig, tool_outputs: Dict[str, Any]) -> Dict[str, Any]:
    user = "以下是真实测试/检查输出，请给出结论JSON：\n" + json.dumps(tool_outputs, ensure_ascii=False, indent=2)
    input_text = f"{TEST_AGENT_SYSTEM}\n\n{user}"
    text = client.responses(model=cfg.model_test, input_text=input_text)
    try:
        return json.loads(text)
    except Exception:
        return {
            "decision": "FAIL",
            "repro_steps": [],
            "failure_summary": "测试Agent未输出有效JSON",
            "required_fix": ["让测试Agent按要求输出严格JSON"],
            "files_to_check": [],
            "raw": text,
        }
