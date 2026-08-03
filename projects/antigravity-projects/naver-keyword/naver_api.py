import os
import time
import requests
import hashlib
import hmac
import base64
from dotenv import load_dotenv

# 루트 .env 로드
load_dotenv(os.path.join(os.path.dirname(__file__), '../../../../.env'))

def generate_signature(timestamp, method, uri, secret_key):
    message = f"{timestamp}.{method}.{uri}"
    hash = hmac.new(secret_key.encode("utf-8"), message.encode("utf-8"), hashlib.sha256)
    return base64.b64encode(hash.digest()).decode("utf-8")

def get_related_keywords(seed_keyword: str) -> list:
    """
    네이버 검색광고 API(RelKwdStat) 연동 로직
    (실제 연동 전 기본 뼈대 및 모킹용 구조)
    """
    # TODO: 향후 실제 API 연동 로직 삽입
    # 임시 반환 값 (테스트/설계 확인용)
    return [{"keyword": seed_keyword, "mobile_search_vol": 1000}]

def get_shopping_item_count(keyword: str) -> int:
    """
    네이버 쇼핑 오픈API 연동 로직
    """
    # 레드팀 지적사항: 무분별한 연속 호출로 인한 Rate Limit 회피
    time.sleep(0.2)
    
    # TODO: 향후 실제 API 연동 로직 삽입
    return 500
