from fastapi import FastAPI, UploadFile, File, HTTPException, Header
import os
import json
from typing import Optional

app = FastAPI(title="AgriTech Admin API")
BASE_DIR = os.path.dirname(__file__)
RULES_DIR = os.path.join(BASE_DIR, "rules")
CROP_FACTS = os.path.join(BASE_DIR, "crop_facts.json")
TERMS_PATH = os.path.join(BASE_DIR, "..", "i18n", "local_terms.json")

ADMIN_TOKEN = os.environ.get("AGRI_ADMIN_TOKEN") or "secret-token"


def _check_auth(x_admin_token: Optional[str]):
    if x_admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.get("/admin/crops/{crop}/rules")
def list_rules(crop: str, x_admin_token: Optional[str] = Header(None)):
    _check_auth(x_admin_token)
    path = os.path.join(RULES_DIR, f"{crop}.json")
    if not os.path.exists(path):
        return {"rules": []}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


@app.post("/admin/crops/{crop}/rules")
def add_rule(crop: str, rule: dict, x_admin_token: Optional[str] = Header(None)):
    _check_auth(x_admin_token)
    path = os.path.join(RULES_DIR, f"{crop}.json")
    data = {"crop": crop, "rules": []}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    data.get("rules", []).append(rule)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return {"ok": True}


@app.put("/admin/local_terms")
def upload_local_terms(file: UploadFile = File(...), x_admin_token: Optional[str] = Header(None)):
    _check_auth(x_admin_token)
    content = file.file.read()
    try:
        json.loads(content)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON file")
    with open(TERMS_PATH, "wb") as f:
        f.write(content)
    return {"ok": True}


@app.post("/admin/crop_facts")
def add_crop_fact(item: dict, x_admin_token: Optional[str] = Header(None)):
    _check_auth(x_admin_token)
    arr = []
    if os.path.exists(CROP_FACTS):
        with open(CROP_FACTS, "r", encoding="utf-8") as f:
            arr = json.load(f)
    arr.append(item)
    with open(CROP_FACTS, "w", encoding="utf-8") as f:
        json.dump(arr, f, indent=2, ensure_ascii=False)
    return {"ok": True}

