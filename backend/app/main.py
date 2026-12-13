"""Frame finder API.

    uvicorn app.main:app --reload
"""
import os
from typing import Any, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from . import db, ranking

app = FastAPI(title="Frame finder API")
app.add_middleware(CORSMiddleware, allow_origins=os.environ.get("ALLOWED_ORIGINS", "*").split(","),
                   allow_methods=["GET", "POST"], allow_headers=["*"])
con = db.connect()


class Profile(BaseModel):
    model_config = {"extra": "allow"}
    faceShape: Optional[str] = None
    undertone: Optional[str] = None
    frameSize: Optional[str] = None
    vibe: Optional[str] = None
    material: Optional[str] = None
    recommendedStyles: list[str] = []
    recommendedColours: list[str] = []
    catalogueFilter: Optional[dict[str, Any]] = None


class Feedback(BaseModel):
    happy: Optional[str] = None
    comments: str = ""
    profile: Optional[dict[str, Any]] = None


@app.get("/health")
def health():
    return {"ok": True, "frames": con.execute("SELECT COUNT(*) FROM frames").fetchone()[0]}


@app.post("/match")
def match(p: Profile, limit: int = 12):
    prof = p.model_dump()
    frames = ranking.match(db.all_frames(con), prof, limit=min(limit, 50))
    links = {s: ranking.shop_links(s, (p.recommendedColours or [""])[0]) for s in p.recommendedStyles[:3]}
    return {"frames": frames, "shopLinks": links}


@app.post("/feedback")
def feedback(f: Feedback):
    db.add_feedback(con, f.happy, f.comments[:5000], f.profile)
    return {"saved": True}
