import os
import sys
import pandas as pd
from rich.console import Console
from rich.table import Table
from naver_api import get_related_keywords

# 레드팀 지적사항 반영: 타사 브랜드 등 제외할 키워드 목록
NEGATIVE_KEYWORDS = ["닥터포헤어", "폴리젠", "타사브랜드"]

def main():
    if len(sys.argv) < 2:
        print("사용법: python main.py <시드_키워드>")
        return
        
    seed = sys.argv[1]
    console = Console()
    
    with console.status(f"[bold green]'{seed}' 연관 키워드 수집 및 분석 중..."):
        keywords = get_related_keywords(seed)
        
    table = Table(title=f"'{seed}' 고효율 롱테일 키워드 분석 (모바일 기준)")
    table.add_column("키워드", style="cyan")
    table.add_column("모바일 검색량", justify="right")
    table.add_column("모바일 클릭률(%)", justify="right")
    table.add_column("예상 월 클릭수", justify="right", style="green")
    
    results = []
    
    for kw in keywords:
        kwd = kw["keyword"]
        
        # 제외 키워드 필터링
        if any(neg in kwd for neg in NEGATIVE_KEYWORDS):
            continue
            
        search_vol = kw["mobile_search_vol"]
        ctr = kw["mobile_ctr"]
        
        # 예상 월 클릭수 (검색량 * 클릭률)
        expected_clicks = search_vol * (ctr / 100)
        
        # 검색량이 너무 낮거나(예: 10미만) 예상 클릭수가 없는 것은 필터링
        if search_vol >= 50 and expected_clicks > 0:
            results.append((kwd, search_vol, ctr, expected_clicks))
        
    # 예상 월 클릭수(실질적 수요와 반응률의 조합) 높은 순으로 정렬
    results.sort(key=lambda x: x[3], reverse=True)
    
    df_data = []
    # 상위 30개만 터미널에 출력 (CSV는 전체 저장)
    for i, row in enumerate(results):
        if i < 30:
            table.add_row(row[0], f"{row[1]:,}", f"{row[2]:.2f}%", f"{row[3]:.1f}")
        df_data.append({
            "Keyword": row[0], 
            "Mobile_SearchVol": row[1], 
            "Mobile_CTR": row[2], 
            "Expected_Clicks": row[3]
        })
        
    console.print(table)
    
    if df_data:
        df = pd.DataFrame(df_data)
        
        # 파일 저장 경로 설정 (프로젝트 루트의 output-data 폴더)
        output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output-data")
        os.makedirs(output_dir, exist_ok=True)
        
        csv_filename = os.path.join(output_dir, f"{seed}_golden_keywords.csv")
        df.to_csv(csv_filename, index=False, encoding="utf-8-sig")
        console.print(f"\n[bold blue]분석 결과가 '{csv_filename}' 파일에 저장되었습니다.")
    else:
        console.print("[bold red]결과가 없습니다.")

if __name__ == "__main__":
    main()
