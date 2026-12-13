import os, tempfile
os.environ["FRAMES_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from app import importer, main
from app.tagging import tag_product

HERE = os.path.dirname(__file__)


def test_tagging():
    t = tag_product("Cat-Eye Tortoise", "acetate havana 51-18-140")
    assert t["styles"] == ["cateye"]
    assert t["colours"][0] == {"name": "tortoise", "family": "warm"}
    assert t["material"] == "acetate" and t["size"] == "medium"
    assert tag_product("Rose gold round")["colours"] == [{"name": "rose gold", "family": "neutral"}]


def test_import_match_feedback():
    importer.main([os.path.join(HERE, "..", "data", "sample_feed.csv"), "--source", "sample", "--db", os.environ["FRAMES_DB"]])
    c = TestClient(main.app)
    assert c.get("/health").json()["frames"] == 6
    r = c.post("/match", json={"undertone": "warm", "frameSize": "medium", "recommendedStyles": ["cateye", "aviator", "round"],
                               "recommendedColours": ["Tortoiseshell"], "catalogueFilter": {"excludeRimless": True}}).json()
    names = [f["name"] for f in r["frames"]]
    assert names[0] == "SAMPLE Cat-Eye Tortoise"
    assert "SAMPLE Rimless Silver" not in names
    assert len(r["shopLinks"]["cateye"]) == 5
    assert c.post("/feedback", json={"happy": "partly", "comments": "more colour"}).json() == {"saved": True}
