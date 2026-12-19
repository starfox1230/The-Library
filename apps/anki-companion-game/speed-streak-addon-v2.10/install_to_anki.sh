#!/bin/sh

set -eu

ADDON_FOLDER_NAME="${1:-speed_streak_v2_10}"
case "$ADDON_FOLDER_NAME" in
  ""|.|..|*/*|*\\*) echo "Add-on folder name must be a simple folder name." >&2; exit 1 ;;
esac
SOURCE_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
case "$(uname -s)" in
  Darwin) DEFAULT_ANKI_ROOT="$HOME/Library/Application Support/Anki2/addons21" ;;
  Linux) DEFAULT_ANKI_ROOT="${XDG_DATA_HOME:-$HOME/.local/share}/Anki2/addons21" ;;
  *) echo "Use install_to_anki.ps1 on Windows." >&2; exit 1 ;;
esac
ANKI_ADDONS_ROOT="${ANKI_ADDONS_ROOT:-$DEFAULT_ANKI_ROOT}"
TARGET_DIR="$ANKI_ADDONS_ROOT/$ADDON_FOLDER_NAME"
PREVIOUS_ADDON_FOLDER_NAMES="
speed_streak_v2_09
speed_streak_v2_08
speed_streak_v2_07
speed_streak_v2_06
speed_streak_v2_06_diagnostic
speed_streak_v2_05
speed_streak_v2_04
speed_streak
speed_streak_v1_1
speed_streak_v1_11
speed_streak_v1_12
speed_streak_v1_13
speed_streak_v1_14
speed_streak_v1_15
speed_streak_v1_16
speed_streak_v1_17
speed_streak_v1_20
speed_streak_v1_21
speed_streak_v1_22
speed_streak_v1_23
speed_streak_v1_24
speed_streak_v1_25
speed_streak_v1_26
speed_streak_v1_27
speed_streak_v1_28
speed_streak_v1_28b
speed_streak_v1_29
speed_streak_v1_30
speed_streak_v1_31
speed_streak_v1_32
speed_streak_v1_33
speed_streak_v1_34
speed_streak_v1_35
speed_streak_v1_36
speed_streak_v2_0
speed_streak_v2_01
speed_streak_v2_02
speed_streak_v2_03
1237336370
"
GENERATOR="$SOURCE_DIR/generate_web_assets.py"
REQUIRED_PATHS="
reviewer_overlay.py
web_assets.py
web/overlay.css
web/overlay.js
web/card_timer.css
web/card_timer.js
web/audio_feedback.js
"

if [ ! -d "$ANKI_ADDONS_ROOT" ]; then
  echo "Could not find Anki add-ons folder at $ANKI_ADDONS_ROOT. Open Anki once and verify it is installed." >&2
  exit 1
fi

if [ ! -f "$GENERATOR" ]; then
  echo "Cannot install because the asset generator is missing: $GENERATOR" >&2
  exit 1
fi

if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "Cannot install because Python was not found to generate web_assets.py." >&2
  exit 1
fi

"$PYTHON_BIN" "$GENERATOR"

for required in $REQUIRED_PATHS; do
  if [ ! -e "$SOURCE_DIR/$required" ]; then
    echo "Cannot install because required add-on files are missing: $required" >&2
    exit 1
  fi
done

mkdir -p "$TARGET_DIR"

for previous_name in $PREVIOUS_ADDON_FOLDER_NAMES; do
  [ "$previous_name" = "$ADDON_FOLDER_NAME" ] && continue
  previous_dir="$ANKI_ADDONS_ROOT/$previous_name"
  [ -d "$previous_dir" ] || continue
  if [ -d "$previous_dir/user_files" ] && [ ! -e "$TARGET_DIR/user_files" ]; then
    cp -R "$previous_dir/user_files" "$TARGET_DIR/user_files"
  fi
  if [ -f "$previous_dir/meta.json" ] && [ ! -e "$TARGET_DIR/meta.json" ]; then
    cp "$previous_dir/meta.json" "$TARGET_DIR/meta.json"
  fi
  rm -rf "$previous_dir"
done

for item in "$SOURCE_DIR"/* "$SOURCE_DIR"/.[!.]* "$SOURCE_DIR"/..?*; do
  [ -e "$item" ] || continue
  name="$(basename "$item")"
  [ "$name" = "." ] && continue
  [ "$name" = ".." ] && continue
  [ "$name" = "install_to_anki.sh" ] && continue
  [ "$name" = "generate_web_assets.py" ] && continue
  [ "$name" = ".DS_Store" ] && continue
  case "$name" in
    .pytest_cache|tests|*.ankiaddon|*.zip)
      continue
      ;;
  esac

  destination="$TARGET_DIR/$name"

  if [ "$name" = "meta.json" ] && [ -e "$destination" ]; then
    continue
  fi

  if [ -d "$item" ] && [ "$name" = "user_files" ]; then
    if [ ! -e "$destination" ]; then
      cp -R "$item" "$destination"
    fi
    continue
  fi

  rm -rf "$destination"
  cp -R "$item" "$destination"
done

find "$TARGET_DIR" -type d \( -name __pycache__ -o -name .pytest_cache -o -name .build-poc -o -name .build-release \) -prune -exec rm -rf {} +
find "$TARGET_DIR" -type f -name '*.pyc' -delete
find "$TARGET_DIR" -type f -name 'SpeedStreakHaptics-diagnostic.json' -delete

"$PYTHON_BIN" - "$TARGET_DIR" <<'PY'
import json
import sys
import time
from pathlib import Path

target = Path(sys.argv[1])
meta_path = target / "meta.json"

def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}

manifest = read_json(target / "manifest.json")
default_config = read_json(target / "config.json")
existing_meta = read_json(meta_path)
existing_config = existing_meta.get("config") if isinstance(existing_meta.get("config"), dict) else {}
merged_config = dict(default_config) if isinstance(default_config, dict) else {}
merged_config.update(existing_config)
payload = dict(existing_meta) if isinstance(existing_meta, dict) else {}
payload.update(
    {
        "name": str(manifest.get("name") or target.name),
        "mod": int(time.time()),
        "branch_index": int(manifest.get("branch_index", 1) or 1),
        "disabled": bool(manifest.get("disabled", False)),
    }
)
conflicts = manifest.get("conflicts")
if isinstance(conflicts, list):
    payload["conflicts"] = conflicts
if merged_config:
    payload["config"] = merged_config
meta_path.write_text(json.dumps(payload, ensure_ascii=True), encoding="utf-8")
PY

echo "Installed add-on to: $TARGET_DIR"
echo "Removed previous add-on folders if present."
echo "Preserved add-on data folders: user_files"
echo "Preserved add-on settings files: meta.json"
echo "Restart Anki to load the add-on."
