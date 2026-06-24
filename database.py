import re
import json
import pandas as pd
from datetime import date, datetime, timezone
from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY

_client: Client = None
_last_error: str = None


def get_client() -> Client:
    global _client
    if _client is None:
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


def get_last_error() -> str:
    return _last_error


def init_db():
    try:
        get_client().table("hr_candidates").select("id").limit(1).execute()
    except Exception:
        pass


def get_candidates(role_filter: str = None, source_filter: str = None, status_filter: str = None) -> pd.DataFrame:
    global _last_error
    try:
        query = get_client().table("hr_candidates").select("*").order("created_at", desc=True)
        if role_filter:
            query = query.ilike("role", f"%{role_filter}%")
        if source_filter and source_filter != "All":
            query = query.eq("source_channel", source_filter)
        if status_filter and status_filter != "All":
            query = query.eq("status", status_filter)
        resp = query.execute()
        _last_error = None
        if resp.data:
            return pd.DataFrame(resp.data)
    except Exception as e:
        print(f"[DB] get_candidates error: {e}")
        _last_error = f"Failed to load candidates: {e}"
    return pd.DataFrame()


def get_candidate_count() -> int:
    global _last_error
    try:
        resp = get_client().table("hr_candidates").select("id", count="exact").execute()
        _last_error = None
        return resp.count or 0
    except Exception as e:
        print(f"[DB] get_candidate_count error: {e}")
        _last_error = f"Failed to count candidates: {e}"
        return 0


def get_stats() -> dict:
    global _last_error
    try:
        resp = get_client().table("hr_candidates").select("source_channel, status, role").execute()
        data = resp.data or []
        df = pd.DataFrame(data)
        _last_error = None
        if df.empty:
            return {"total": 0, "by_source": {}, "by_status": {}, "by_role": {}}
        stats = {
            "total": len(df),
            "by_source": df["source_channel"].value_counts().to_dict() if "source_channel" in df else {},
            "by_status": df["status"].value_counts().to_dict() if "status" in df else {},
            "by_role": df["role"].value_counts().head(10).to_dict() if "role" in df else {},
        }
        return stats
    except Exception as e:
        print(f"[DB] get_stats error: {e}")
        _last_error = f"Failed to load stats: {e}"
        return {"total": 0, "by_source": {}, "by_status": {}, "by_role": {}}


def _normalize_url(url: str) -> str:
    if not url:
        return ""
    url = url.lower().strip()
    url = re.sub(r"https?://(www\.)?", "", url)
    url = url.split("?")[0].rstrip("/")
    return url


def save_candidates(records: list) -> tuple[int, int]:
    if not records:
        return 0, 0

    client = get_client()
    saved = 0
    dupes = 0

    # Load existing for dedup
    try:
        existing_resp = client.table("hr_candidates").select("full_name, profile_url").execute()
        existing_names = {r["full_name"].lower().strip() for r in (existing_resp.data or []) if r.get("full_name")}
        existing_urls = {_normalize_url(r["profile_url"]) for r in (existing_resp.data or []) if r.get("profile_url")}
    except Exception:
        existing_names = set()
        existing_urls = set()

    to_insert = []
    for rec in records:
        name = str(rec.get("full_name", "")).lower().strip()
        url = _normalize_url(str(rec.get("profile_url", "") or ""))

        # Deduplicate by name
        if name and name in existing_names:
            dupes += 1
            continue

        # Deduplicate by profile URL
        if url and url in existing_urls:
            dupes += 1
            continue

        # Partial name match
        is_dupe = False
        for en in existing_names:
            if len(name) > 5 and len(en) > 5:
                if name in en or en in name:
                    is_dupe = True
                    break
        if is_dupe:
            dupes += 1
            continue

        clean = {}
        clean["full_name"] = str(rec.get("full_name", "")).strip()
        clean["role"] = str(rec.get("role", "")).strip()
        clean["profile_url"] = str(rec.get("profile_url", "") or "").strip()
        clean["resume_url"] = str(rec.get("resume_url", "") or "").strip()
        clean["skills"] = rec.get("skills") or []
        clean["degree"] = str(rec.get("degree", "") or "").strip()
        clean["degree_completed"] = bool(rec.get("degree_completed", False))
        clean["gpa_percentage"] = str(rec.get("gpa_percentage", "") or "").strip()
        clean["source_channel"] = str(rec.get("source_channel", "")).strip()
        clean["round_number"] = int(rec.get("round_number", 1) or 1)
        clean["location"] = str(rec.get("location", "Manila, Philippines") or "Manila, Philippines").strip()
        clean["status"] = str(rec.get("status", "New") or "New").strip()
        clean["date_found"] = rec.get("date_found") or date.today().isoformat()
        raw = rec.get("raw_data")
        if isinstance(raw, dict):
            clean["raw_data"] = raw
        else:
            clean["raw_data"] = {}

        to_insert.append(clean)
        existing_names.add(name)
        if url:
            existing_urls.add(url)

    if to_insert:
        try:
            for i in range(0, len(to_insert), 50):
                client.table("hr_candidates").insert(to_insert[i:i+50]).execute()
            saved = len(to_insert)
        except Exception as e:
            raise RuntimeError(f"DB insert failed: {e}")

    return saved, dupes


def update_candidate(candidate_id: str, fields: dict):
    try:
        fields["updated_at"] = datetime.now(timezone.utc).isoformat()
        get_client().table("hr_candidates").update(fields).eq("id", candidate_id).execute()
    except Exception as e:
        raise RuntimeError(f"Update failed: {e}")


def delete_candidate(candidate_id: str):
    try:
        get_client().table("hr_candidates").delete().eq("id", candidate_id).execute()
    except Exception as e:
        raise RuntimeError(f"Delete failed: {e}")
