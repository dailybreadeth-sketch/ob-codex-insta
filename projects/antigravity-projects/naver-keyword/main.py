import sys
import pandas as pd
from rich.console import Console
from rich.table import Table
from naver_api import get_related_keywords, get_shopping_item_count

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
        
    table = Table(title=f"'{seed}' 틈새 키워드 분석 결과 (모바일 기준)")
    table.add_column("키워드", style="cyan")
    table.add_column("모바일 검색량", justify="right")
    table.add_column("상품 수", justify="right")
    table.add_column("경쟁률", justify="right", style="green")
    
    results = []
    
    # 상위 20개까지만 분석
    for kw in keywords[:20]:
        kwd = kw["keyword"]
        
        # 제외 키워드 필터링
        if any(neg in kwd for neg in NEGATIVE_KEYWORDS):
            continue
            
        count = get_shopping_item_count(kwd)
        search_vol = kw["mobile_search_vol"]
        
        ratio = count / search_vol if search_vol > 0 else 0
        results.append((kwd, search_vol, count, ratio))
        
    # 경쟁률(공급/수요) 낮은 순으로 정렬
    results.sort(key=lambda x: x[3])
    
    df_data = []
    for row in results:
        # 천 단위 콤마 포맷팅 및 표 출력
        table.add_row(row[0], f"{row[1]:,}", f"{row[2]:,}", f"{row[3]:.2f}")
        df_data.append({
            "Keyword": row[0], 
            "Mobile_SearchVol": row[1], 
            "Item_Count": row[2], 
            "Competition_Ratio": row[3]
        })
        
    console.print(table)
    
    if df_data:
        df = pd.DataFrame(df_data)
        csv_filename = f"{seed}_niche_keywords.csv"
        df.to_csv(csv_filename, index=False, encoding="utf-8-sig")
        console.print(f"\n[bold blue]분석 결과가 '{csv_filename}' 파일에 저장되었습니다.")
    else:
        console.print("[bold red]결과가 없습니다.")

if __name__ == "__main__":
    main()
