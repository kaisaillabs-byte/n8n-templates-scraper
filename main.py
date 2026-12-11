#!/usr/bin/env python3
"""n8n Community Workflow Templates & AI Agency Creators Scraper (Apify PPE Actor)."""
import asyncio
import json
import sys
from datetime import datetime, timezone
import httpx


def parse_workflow(w: dict) -> dict:
    user = w.get("user") or {}
    raw_links = user.get("links")
    links = []
    if isinstance(raw_links, list):
        links = raw_links
    elif isinstance(raw_links, str) and raw_links.strip():
        try:
            parsed = json.loads(raw_links)
            if isinstance(parsed, list):
                links = [str(x) for x in parsed if x]
        except Exception:
            links = [raw_links]

    nodes = w.get("nodes") or []
    node_names = sorted({n.get("displayName") or n.get("name") for n in nodes if isinstance(n, dict) and (n.get("displayName") or n.get("name"))})

    wid = w.get("id")
    purchase_url = w.get("purchaseUrl")
    return {
        "workflow_id": wid,
        "name": w.get("name"),
        "description": (w.get("description") or "")[:600],
        "total_views": int(w.get("totalViews") or 0),
        "is_paid_template": bool(purchase_url),
        "purchase_url": purchase_url,
        "node_count": len(nodes),
        "node_names": node_names,
        "creator_id": user.get("id"),
        "creator_name": user.get("name"),
        "creator_username": user.get("username"),
        "creator_verified": bool(user.get("verified")),
        "creator_bio": user.get("bio"),
        "creator_websites": links,
        "creator_profile_url": f"https://n8n.io/creators/{user.get('username')}/" if user.get("username") else None,
        "created_at": w.get("createdAt"),
        "template_url": f"https://n8n.io/workflows/{wid}/",
        "scraped_at": datetime.now(timezone.utc).isoformat(),
    }


async def run_scraper(inp: dict) -> list[dict]:
    query = str(inp.get("searchQuery") or "").strip()
    cat = str(inp.get("category") or "").strip()
    only_paid = bool(inp.get("onlyPaidTemplates", False))
    only_ver = bool(inp.get("onlyVerifiedCreators", False))
    max_items = int(inp.get("maxItems") or 50)

    out = []
    page = 1
    rows_per_page = min(100, max(30, max_items))

    async with httpx.AsyncClient(follow_redirects=True, timeout=25.0, headers={"User-Agent": "n8nTemplatesScraper/1.0"}) as client:
        while len(out) < max_items:
            params = {"page": page, "rows": rows_per_page}
            if query:
                params["search"] = query
            if cat:
                params["category"] = cat
            r = await client.get("https://api.n8n.io/api/templates/search", params=params)
            r.raise_for_status()
            wfs = r.json().get("workflows") or []
            if not wfs:
                break
            for w in wfs:
                item = parse_workflow(w)
                if only_paid and not item["is_paid_template"]:
                    continue
                if only_ver and not item["creator_verified"]:
                    continue
                out.append(item)
                if len(out) >= max_items:
                    break
            if len(wfs) < rows_per_page:
                break
            page += 1
    return out[:max_items]


async def main():
    try:
        from apify import Actor
        async with Actor:
            inp = await Actor.get_input() or {}
            rows = await run_scraper(inp)
            for row in rows:
                await Actor.push_data(row)
                try:
                    cr = await Actor.charge(event_name="template_scraped", count=1)
                    if getattr(cr, "event_charge_limit_reached", False):
                        break
                except Exception:
                    pass
            Actor.log.info(f"Scraped {len(rows)} n8n workflow & creator records.")
    except ImportError:
        inp = json.loads(sys.argv[1]) if len(sys.argv[1:]) else {"searchQuery": "ai agent", "maxItems": 3}
        print(json.dumps(await run_scraper(inp), indent=2))


if __name__ == "__main__":
    asyncio.run(main())
