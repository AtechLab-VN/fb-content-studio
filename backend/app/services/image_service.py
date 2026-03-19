import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY_UNSPLASH = os.getenv("UNSPLASH_ACCESS_KEY", "").strip()

API_KEY_PEXELS = os.getenv("PEXELS_API_KEY", "").strip()

def search_images(query: str, provider: str = "unsplash", per_page: int = 5):

    provider = provider.lower()

    per_page = max(1, min(int(per_page or 5), 30))

    def _unsplash_fetch(page: int, take: int):
        if not API_KEY_UNSPLASH:
            return {"error": "Missing UNSPLASH_ACCESS_KEY"}

        url = "https://api.unsplash.com/search/photos"
        headers = {"Authorization": f"Client-ID {API_KEY_UNSPLASH}"}
        params = {"query": query, "per_page": take, "page": page}

        response = requests.get(url, headers=headers, params=params, timeout=30)
        if response.status_code != 200:
            return {"error": response.text}

        data = response.json()
        results = []
        for photo in data.get("results", []):
            results.append({
                "id": photo.get("id"),
                "url": (photo.get("links") or {}).get("html"),
                "image": (photo.get("urls") or {}).get("regular"),
                "author": (photo.get("user") or {}).get("name"),
                "title": photo.get("alt_description") or photo.get("description")
            })
        return results

    def _pexels_fetch(page: int, take: int):
        if not API_KEY_PEXELS:
            return {"error": "Missing PEXELS_API_KEY"}

        url = "https://api.pexels.com/v1/search"
        headers = {"Authorization": API_KEY_PEXELS}
        params = {"query": query, "per_page": take, "page": page}

        response = requests.get(url, headers=headers, params=params, timeout=30)
        if response.status_code != 200:
            return {"error": response.text}

        data = response.json()
        results = []
        for photo in data.get("photos", []):
            src = photo.get("src") or {}
            results.append({
                "id": photo.get("id"),
                "url": photo.get("url"),
                "image": src.get("large") or src.get("medium") or src.get("original"),
                "author": photo.get("photographer"),
                "title": photo.get("alt")
            })
        return results

    def _accumulate(fetch_fn):
        results = []
        seen = set()
        # lấy tối đa 3 trang để cố gắng đủ số ảnh yêu cầu
        for page in range(1, 4):
            remaining = per_page - len(results)
            if remaining <= 0:
                break
            batch = fetch_fn(page, min(30, remaining))
            if isinstance(batch, dict) and batch.get("error"):
                return batch
            if not batch:
                break
            for item in batch:
                img = item.get("image")
                if not img or img in seen:
                    continue
                seen.add(img)
                results.append(item)
                if len(results) >= per_page:
                    break
        return results

    if provider == "unsplash":
        return _accumulate(_unsplash_fetch)

    if provider == "pexels":
        return _accumulate(_pexels_fetch)

    if provider == "all":
        # ưu tiên Unsplash, thiếu thì bù Pexels
        a = _accumulate(_unsplash_fetch)
        if isinstance(a, dict) and a.get("error"):
            a = []
        if len(a) >= per_page:
            return a[:per_page]
        b = _accumulate(_pexels_fetch)
        if isinstance(b, dict) and b.get("error"):
            b = []
        merged = a + [x for x in b if x.get("image") and x.get("image") not in {i.get("image") for i in a}]
        return merged[:per_page]

    return {"error": f"Unknown provider: {provider}"}