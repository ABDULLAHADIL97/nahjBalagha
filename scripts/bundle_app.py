#!/usr/bin/env python3
"""
Bundle app_template.html + verified nahj-al-balagha.json + Nano Banana cover art
into self-contained single-file HTML builds with full integrity checks.
"""
import json
import os
import re
from pathlib import Path

ROOT = Path("/home/antigravity/durar-nahj-al-balagha")
TEMPLATE_PATH = ROOT / "app_template.html"
DATA_PATH = ROOT / "data/nahj-al-balagha.json"
COVERS_PATH = ROOT / "assets/covers_b64.json"
OUT_INDEX = ROOT / "index.html"
OUT_ARTIFACT = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "12c3a00d-8efe-4fb0-8c95-1e612fcbd82f/durar-nahj-al-balagha.html"
)


def main():
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    data_obj = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    covers_obj = json.loads(COVERS_PATH.read_text(encoding="utf-8"))

    valid_ids = {it["id"] for it in data_obj["items"]}

    # Verify every hardcoded item ID in app_template.html exists in dataset!
    referenced_ids = set(re.findall(r'"((?:hikma|kitab|khutba|ghareeb|intro)-\d+)"', template))
    missing = sorted(referenced_ids - valid_ids)
    assert not missing, f"Missing referenced IDs in template: {missing}"
    print(f"Verified all {len(referenced_ids)} curated anchor & daily pool IDs exist in dataset!")

    # Escape </script> safely inside JSON payloads
    data_json = json.dumps(data_obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    covers_json = json.dumps(covers_obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    assert "/*__NAHJ_DATA__*/" in template
    assert "/*__COVERS_DATA__*/" in template

    bundled = template.replace("/*__NAHJ_DATA__*/", data_json).replace("/*__COVERS_DATA__*/", covers_json)

    OUT_INDEX.write_text(bundled, encoding="utf-8")
    OUT_ARTIFACT.write_text(bundled, encoding="utf-8")

    print(f"Built {OUT_INDEX} ({os.path.getsize(OUT_INDEX):,} bytes)")
    print(f"Built {OUT_ARTIFACT} ({os.path.getsize(OUT_ARTIFACT):,} bytes)")


if __name__ == "__main__":
    main()
