import os
import pytest
from naver_api import get_related_keywords, get_shopping_item_count

def test_get_related_keywords_mock(mocker):
    # API 요청을 모킹(mock)하여 결과 확인
    mocker.patch('naver_api.get_related_keywords', return_value=[
        {"keyword": "테스트", "mobile_search_vol": 1000}
    ])
    result = get_related_keywords("테스트")
    
    assert len(result) > 0
    assert "keyword" in result[0]
    assert "mobile_search_vol" in result[0]

def test_get_shopping_item_count_mock(mocker):
    mocker.patch('naver_api.get_shopping_item_count', return_value=500)
    count = get_shopping_item_count("테스트")
    assert count == 500
