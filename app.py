import os
import re
import asyncio
from flask import Flask, jsonify, request
import httpx
from cachetools import TTLCache
from dotenv import load_dotenv

load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
CACHE_TTL = int(os.getenv("CACHE_TTL", 60))   
PORT = int(os.getenv("PORT", 5000))

app = Flask(__name__)

cache = TTLCache(maxsize=1000, ttl=CACHE_TTL)

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "flask-user-gists"
}
if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"token {GITHUB_TOKEN}"

"""Validate GitHub username"""
def isValidUsername(username: str) -> bool:
    return re.match(r"^[a-z\d](?:[a-z\d]|-(?=[a-z\d])){0,38}$", username) is not None

"""Async helper to fetch gists from GitHub API."""
async def fetchGistsFromGithub(user: str, page: int, per_page: int):
    url = f"https://api.github.com/users/{user}/gists"

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url, headers=HEADERS, params={"page": page, "per_page": per_page})

    if resp.status_code == 404:
        return {"error": "User not found"}, 404
    elif resp.status_code == 403:
        return {"error": "Access Denied"}, 403
    elif resp.status_code != 200:
        return {"error": f"GitHub API error: {resp.status_code}"}, resp.status_code

    data = resp.json()
    gists = [
        {
            "id": g["id"],
            "url": g["html_url"],
            "description": g["description"],
            "created_at": g["created_at"],
            "updated_at": g["updated_at"],
            "files": [
                {
                    "filename": f["filename"],
                    "language": f["language"],
                    "raw_url": f["raw_url"],
                    "size": f["size"],
                }
                for f in g["files"].values()
            ],
        }
        for g in data
    ]
    return gists, 200


@app.route("/<user>", methods=["GET"])
def getUserGists(user):
    """HTTP endpoint to get public gists of a GitHub user."""
    if not isValidUsername(user):
        return jsonify({"error": "Invalid GitHub username"}), 400

    # Query parameters
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 30))
    per_page = max(1, min(per_page, 100))

    cache_key = f"{user}:{page}:{per_page}"
    if cache_key in cache:
        return jsonify({"source": "cache", "gists": cache[cache_key]}), 200

    # Run async call in event loop
    gists, status = asyncio.run(fetchGistsFromGithub(user, page, per_page))
    if status != 200:
        return jsonify(gists), status

    cache[cache_key] = gists
    return jsonify({"source": "github", "gists": gists}), 200


if __name__ == "__main__":
    print(f"🚀 Server running on http://127.0.0.1:{PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=False)
