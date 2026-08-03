import os
import time
import requests
import hashlib
import hmac
import base64
from dotenv import load_dotenv

# 루트 .env 로드 (src 폴더 기준 4단계 위)
load_dotenv(os.path.join(os.path.dirname(__file__), '../../../../.env'))

# 네이버 검색광고(SA) API 키
SA_CUSTOMER_ID = os.getenv('NAVER_CUSTOMER_ID', '')
SA_API_KEY = os.getenv('NAVER_ACCESS_LICENSE', '')
SA_SECRET_KEY = os.getenv('NAVER_SECRET_KEY', '')
SA_BASE_URL = "https://api.searchad.naver.com"

def generate_signature(timestamp, method, uri, secret_key):
    message = f"{timestamp}.{method}.{uri}"
    hash = hmac.new(secret_key.encode("utf-8"), message.encode("utf-8"), hashlib.sha256)
    return base64.b64encode(hash.digest()).decode("utf-8")

def get_sa_headers(method, uri):
    timestamp = str(int(time.time() * 1000))
    signature = generate_signature(timestamp, method, uri, SA_SECRET_KEY)
    return {
        "Content-Type": "application/json; charset=UTF-8",
        "X-Timestamp": timestamp,
        "X-API-KEY": SA_API_KEY,
        "X-Customer": str(SA_CUSTOMER_ID),
        "X-Signature": signature
    }

def get_related_keywords(seed_keyword: str) -> list:
    """
    네이버 검색광고 API(RelKwdStat) 연동 로직
    """
    uri = "/keywordstool"
    method = "GET"
    params = {
        "hintKeywords": seed_keyword,
        "showDetail": 1
    }
    
    # SA API는 초당 1~2회 제한 권장
    time.sleep(1.0)
    
    response = requests.get(SA_BASE_URL + uri, params=params, headers=get_sa_headers(method, uri))
    
    if response.status_code == 200:
        data = response.json().get("keywordList", [])
        results = []
        for item in data:
            # 모바일 검색량만 추출 (문자열 "< 10" 등 처리)
            mobile_qc = item.get("monthlyMobileQcCnt", 0)
            if isinstance(mobile_qc, str) and "<" in mobile_qc:
                mobile_qc = 10
                
            mobile_ctr = item.get("monthlyAveMobileCtr", 0.0)
            
            results.append({
                "keyword": item.get("relKeyword", ""),
                "mobile_search_vol": int(mobile_qc),
                "mobile_ctr": float(mobile_ctr)
            })
        return results
    else:
        print(f"SA API Error: {response.status_code}")
        return []
