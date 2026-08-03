import sys
import asyncio
from google.antigravity import Agent
from agent_config import agent_config

async def main():
    file_path = "/Users/hejjoon/Workspace/osdn_claudecode/wiki/inbox/drop"
    if len(sys.argv) > 1:
        file_path = sys.argv[1]

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
    except FileNotFoundError:
        print(f"오류: 입력 파일을 찾을 수 없습니다 ({file_path})")
        return

    if not content:
        print("오류: 입력 파일이 비어 있습니다.")
        return

    print("에이전트가 브랜드시트를 추출 중입니다...\n")
    
    try:
        async with Agent(agent_config) as agent:
            response = await agent.chat(content)
            data = await response.structured_output()
            
            if data:
                print("========================================")
                print("✨ 브랜드시트 추출 완료 (Visible Format)")
                print("========================================")
                
                print("\n[Brand Core]")
                print(f"- Vision: {data.get('brand_core', {}).get('vision')}")
                print(f"- Mission: {data.get('brand_core', {}).get('mission')}")
                print(f"- Core Values: {', '.join(data.get('brand_core', {}).get('core_values', []))}")
                
                print(f"\n[Persona & Target]\n- {data.get('persona_and_target')}")
                
                print("\n[Tone & Manner]")
                print(f"- Style: {data.get('tone_and_manner', {}).get('style')}")
                print(f"- USE: {', '.join(data.get('tone_and_manner', {}).get('use_words', []))}")
                print(f"- AVOID: {', '.join(data.get('tone_and_manner', {}).get('avoid_words', []))}")
                
                print("\n[Design Guide]")
                logo = data.get('logo_guide')
                if logo:
                    print(f"- Logo Shape: {logo.get('shape')}")
                    print(f"- Clear Space: {logo.get('clear_space')}")
                    
                colors = data.get('color_palette')
                if colors:
                    print(f"- Primary Colors: {', '.join(colors.get('primary_colors', []))}")
                    print(f"- Secondary Colors: {', '.join(colors.get('secondary_colors', []))}")
                    
                typo = data.get('typography')
                if typo:
                    print(f"- En Font: {typo.get('english_font')}")
                    print(f"- Kr Font: {typo.get('korean_font')}")
                    
                print("========================================")
            else:
                print("오류: 구조화된 데이터를 추출하지 못했습니다.")
    except Exception as e:
        print(f"에이전트 실행 중 오류가 발생했습니다: {e}")

if __name__ == "__main__":
    asyncio.run(main())
