from google.antigravity import LocalAgentConfig
from schema import BrandSheet

system_instruction = """
당신은 브랜드 철학 및 가이드라인 텍스트를 읽고, 핵심만 요약하여 브랜드시트를 도출하는 에이전트입니다.
불필요한 서술을 버리고, 반드시 정의된 JSON 스키마 구조에 맞춰 명확하고 간결하게 응답하세요.
문맥상 로고, 색상, 서체 정보가 없으면 해당 필드는 비워두세요.
"""

agent_config = LocalAgentConfig(
    system_instruction=system_instruction,
    response_schema=BrandSheet,
)
