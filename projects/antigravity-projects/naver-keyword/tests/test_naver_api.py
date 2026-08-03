import os
import sys
import pytest

# src 경로 추가
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from naver_api import get_related_keywords

def test_get_related_keywords_mock(mocker):
    # API 요청을 모킹(mock)하여 결과 확인
    mocker.patch('naver_api.get_related_keywords', return_value=[
        {"keyword": "테스트", "mobile_search_vol": 1000}
    ])
    result = get_related_keywords("테스트")
    
    assert len(result) > 0
    assert "keyword" in result[0]
    assert "mobile_search_vol" in result[0]

