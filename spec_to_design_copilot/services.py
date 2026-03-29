import json
from typing import Any, Dict

from .llm_client import call_llm, extract_json
from .prompts import (
    ARCH_SYSTEM,
    ARCH_USER_TEMPLATE,
    COMPARE_SYSTEM,
    COMPARE_USER_TEMPLATE,
    PPA_SYSTEM,
    PPA_USER_TEMPLATE,
    QUESTIONS_SYSTEM,
    QUESTIONS_USER_TEMPLATE,
    REVIEW_SYSTEM,
    REVIEW_USER_TEMPLATE,
    SPEC_SYSTEM,
    SPEC_USER_TEMPLATE,
    VERILOG_SYSTEM,
    VERILOG_USER_TEMPLATE,
)


def generate_design_artifacts(user_input: str) -> Dict[str, Any]:
    spec_text = call_llm(SPEC_SYSTEM, SPEC_USER_TEMPLATE.format(user_input=user_input), temperature=0.1)
    parsed_json = extract_json(spec_text)
    parsed_json_pretty = json.dumps(parsed_json, indent=2)

    architecture = call_llm(
        ARCH_SYSTEM,
        ARCH_USER_TEMPLATE.format(parsed_json=parsed_json_pretty),
        temperature=0.2,
    )
    ppa = call_llm(
        PPA_SYSTEM,
        PPA_USER_TEMPLATE.format(parsed_json=parsed_json_pretty),
        temperature=0.2,
    )
    verilog = call_llm(
        VERILOG_SYSTEM,
        VERILOG_USER_TEMPLATE.format(parsed_json=parsed_json_pretty),
        temperature=0.1,
    )
    questions = call_llm(
        QUESTIONS_SYSTEM,
        QUESTIONS_USER_TEMPLATE.format(parsed_json=parsed_json_pretty),
        temperature=0.2,
    )

    return {
        "parsed_json": parsed_json,
        "parsed_json_pretty": parsed_json_pretty,
        "architecture": architecture,
        "ppa": ppa,
        "verilog": verilog,
        "questions": questions,
    }


def review_design_risks(user_input: str, parsed_json_pretty: str) -> str:
    return call_llm(
        REVIEW_SYSTEM,
        REVIEW_USER_TEMPLATE.format(user_input=user_input, parsed_json=parsed_json_pretty),
        temperature=0.2,
    )


def compare_design_options(parsed_json_pretty: str) -> str:
    return call_llm(
        COMPARE_SYSTEM,
        COMPARE_USER_TEMPLATE.format(parsed_json=parsed_json_pretty),
        temperature=0.3,
    )
