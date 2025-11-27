import pytest
import json
import asyncio
from unittest.mock import patch, AsyncMock
from app import app, isValidUsername, fetchGistsFromGithub, cache

"""Test UserName"""
def testValidUsername():
    assert isValidUsername("octocat")
    assert isValidUsername("john-doe")

def testInvalidUsername():
    assert not isValidUsername("INVALID_USER")
    assert not isValidUsername("-badname")
    assert not isValidUsername("badname-")

""" Mock Github call"""
@patch("httpx.AsyncClient.get")
def testFetchGistsSuccess(mock_get):
    # Mock GitHub API response
    mock_get.return_value.status_code = 200
    mock_get.return_value.json = lambda: [
        {
            "id": "1",
            "html_url": "url",
            "description": "desc",
            "created_at": "2023",
            "updated_at": "2023",
            "files": {
                "a.txt": {
                    "filename": "a.txt",
                    "language": "Text",
                    "raw_url": "raw",
                    "size": 10
                }
            }
        }
    ]

    gists, status = asyncio.run(fetchGistsFromGithub("octocat", 1, 30))

    assert status == 200
    assert gists[0]["id"] == "1"

""" Test Error Response"""
@patch("httpx.AsyncClient.get")
def test_fetch_404(mock_get):
    mock_get.return_value.status_code = 404

    resp, status = asyncio.run(fetchGistsFromGithub("ghost", 1, 30))

    assert status == 404
    assert resp["error"] == "User not found"


@patch("httpx.AsyncClient.get")
def test_fetch_403(mock_get):
    mock_get.return_value.status_code = 403

    resp, status = asyncio.run(fetchGistsFromGithub("blocked", 1, 30))

    assert status == 403
    assert resp["error"] == "Access Denied"

""" Test Flask Route"""
@patch("app.fetchGistsFromGithub", new_callable=AsyncMock)
def testflaskRoute(mock_fetch):
    mock_fetch.return_value = ([], 200)

    client = app.test_client()
    response = client.get("/octocat")

    data = json.loads(response.data)

    assert response.status_code == 200
    assert data["source"] == "github"


""" Test Caching"""
@patch("app.fetchGistsFromGithub", new_callable=AsyncMock)
def testCache(mock_fetch):
    mock_fetch.return_value = ([], 200)

    client = app.test_client()

    cache.clear()

    res1 = client.get("/cacheuser")
    assert json.loads(res1.data)["source"] == "github"

    res2 = client.get("/cacheuser")
    assert json.loads(res2.data)["source"] == "cache"
