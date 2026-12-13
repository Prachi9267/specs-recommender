"""SQLite storage for frames and feedback."""
import json, os, sqlite3, time

DB_PATH = os.environ.get("FRAMES_DB", os.path.join(os.path.dirname(__file__), "..", "data", "frames.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS frames(
  id INTEGER PRIMARY KEY,
  source TEXT NOT NULL,          -- where the data came from (a feed name)
  name TEXT NOT NULL,
  brand TEXT,
  price REAL, currency TEXT,
  url TEXT UNIQUE NOT NULL,
  image_url TEXT,
  cutout_path TEXT,              -- transparent PNG for the try-on, if made
  styles TEXT NOT NULL,          -- JSON list of style ids
  colours TEXT NOT NULL,         -- JSON list of {name, family}
  material TEXT, size TEXT,
  updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS feedback(
  id INTEGER PRIMARY KEY,
  happy TEXT, comments TEXT, profile TEXT, created_at REAL NOT NULL
);
"""


def connect(path=None):
    path = path or DB_PATH
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    con = sqlite3.connect(path, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def upsert_frame(con, f):
    con.execute(
        """INSERT INTO frames(source,name,brand,price,currency,url,image_url,styles,colours,material,size,updated_at)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(url) DO UPDATE SET name=excluded.name, brand=excluded.brand, price=excluded.price,
             currency=excluded.currency, image_url=excluded.image_url, styles=excluded.styles,
             colours=excluded.colours, material=excluded.material, size=excluded.size, updated_at=excluded.updated_at""",
        (f["source"], f["name"], f.get("brand"), f.get("price"), f.get("currency"), f["url"], f.get("image_url"),
         json.dumps(f["styles"]), json.dumps(f["colours"]), f.get("material"), f.get("size"), time.time()))


def all_frames(con):
    out = []
    for r in con.execute("SELECT * FROM frames"):
        d = dict(r)
        d["styles"], d["colours"] = json.loads(d["styles"]), json.loads(d["colours"])
        out.append(d)
    return out


def add_feedback(con, happy, comments, profile):
    con.execute("INSERT INTO feedback(happy,comments,profile,created_at) VALUES(?,?,?,?)",
                (happy, comments, json.dumps(profile) if profile else None, time.time()))
    con.commit()
