#!/usr/bin/env bash
# ЯЗЫКОВАЯ ВЕРСИЯ ВЫПУСКА ОДНОЙ КОМАНДОЙ (его слово 16.12.2026). Всё тяжёлое — в облаке GitHub; локально только git/gh/cp.
#
#   ./yazyk.sh en dub                 — дубляж её клоном + расшифровка в облаке → golos/olga_en.* в git
#   ./yazyk.sh en check               — словарь полный? (lang/<день>-en.json + common-en.json)
#   ./yazyk.sh en proby "20,64,114"   — пробы кадров языковой версии (лист в scratch/proby-en)
#   ./yazyk.sh en kusok "01,02,03,04" "/mnt/d/…/СВОЙ-МОНТАЖ"   — КУСОК (первая минута) файлом ему — его правило: сперва кусок, полный после «да»
#   ./yazyk.sh en full "/mnt/d/…/СВОЙ-МОНТАЖ"   — полный прогон → файл …-EN.mp4 в указанную папку
#   ./yazyk.sh en all "/mnt/d/…/СВОЙ-МОНТАЖ"    — dub → check → full подряд
# Переменные: DUB_SPEED=1.1 (темп дубляжа), UNDER_DB=-28 (русский оригинал под дубляжом).
set -euo pipefail
cd "$(dirname "$0")"
export GH_CONFIG_DIR="${GH_CONFIG_DIR:-$HOME/.config/gh-lin}"
REPO="lin0916889227-code/olga-digest"
LANG_CODE="${1:?язык: en|es}"; CMD="${2:?dub|check|proby|kusok|full|all}"; ARG="${3:-}"; ARG4="${4:-}"
BRANCH="$(git rev-parse --abbrev-ref HEAD)"
DAY="$(python3 -c "import re,sys; m=re.search(r'DAY\s*=\s*\"([^\"]+)\"', open('engine/scenes.py',encoding='utf-8').read()); print(m.group(1))")"
SOURCES="sources-$DAY"
SCRATCH="${SCRATCH:-/tmp/olga-yazyk}"; mkdir -p "$SCRATCH"

say() { printf '\n== %s\n' "$*"; }
run_and_wait() {  # запуск olga.yml с аргументами, ожидание, печать id
  gh workflow run olga.yml -R "$REPO" --ref "$BRANCH" "$@" >/dev/null
  sleep 8
  RUN_ID="$(gh run list -R "$REPO" --workflow=olga.yml -b "$BRANCH" -L 1 --json databaseId -q '.[0].databaseId')"
  say "прогон $RUN_ID — жду"
  gh run watch "$RUN_ID" -R "$REPO" --exit-status --interval 30 >/dev/null || { gh run view "$RUN_ID" -R "$REPO" --log-failed | tail -40; exit 1; }
}

do_dub() {
  say "дубляж $LANG_CODE в облаке (ветка $BRANCH)"
  git status --short engine/golos | grep -q . && { echo "в engine/golos есть незакоммиченное — сначала коммит/пуш"; exit 1; }
  run_and_wait -f scenes='[]' -f dub="$LANG_CODE" -f dub_speed="${DUB_SPEED:-}" -f sources="$SOURCES"
  rm -rf "$SCRATCH/dub-$LANG_CODE"; gh run download "$RUN_ID" -R "$REPO" -n "olga-dub-$LANG_CODE" -D "$SCRATCH/dub-$LANG_CODE"
  cp "$SCRATCH/dub-$LANG_CODE/olga_$LANG_CODE.mp3" "$SCRATCH/dub-$LANG_CODE/olga_$LANG_CODE.json" "$SCRATCH/dub-$LANG_CODE/olga_${LANG_CODE}_text.txt" engine/golos/
  cp "$SCRATCH/dub-$LANG_CODE/dub_report.txt" "engine/lang/dub-report-$DAY-$LANG_CODE.txt"
  git add engine/golos/olga_$LANG_CODE.mp3 engine/golos/olga_$LANG_CODE.json engine/golos/olga_${LANG_CODE}_text.txt "engine/lang/dub-report-$DAY-$LANG_CODE.txt"
  git commit -q -m "day-$DAY: дубляж $LANG_CODE (dubbing.py, прогон $RUN_ID)" && git push -q
  say "дубляж в git; отчёт по фразам — engine/lang/dub-report-$DAY-$LANG_CODE.txt (ускорено/подрезано — смотреть)"
  grep -c "ПОДРЕЗ" "engine/lang/dub-report-$DAY-$LANG_CODE.txt" | sed 's/^/подрезанных фраз: /' || true
}

do_check() {
  say "словарь $DAY/$LANG_CODE"
  (cd engine && python3 yazyk.py check "$DAY" "$LANG_CODE")
  (cd engine && OLGA_LANG="$LANG_CODE" python3 scenes.py >/dev/null) && say "раскадровка на $LANG_CODE импортируется (гейты зелёные)"
}

scene_ids() { (cd engine && OLGA_LANG="$LANG_CODE" python3 -c "import json,scenes; print(json.dumps([s['id'] for s in scenes.SCENES]))" 2>/dev/null | tail -1); }

do_proby() {
  say "пробы $LANG_CODE: $ARG"
  run_and_wait -f scenes='[]' -f lang="$LANG_CODE" -f sources="$SOURCES" -f proby="$ARG"
  rm -rf "$SCRATCH/proby-$LANG_CODE"; gh run download "$RUN_ID" -R "$REPO" -n olga-proby -D "$SCRATCH/proby-$LANG_CODE"
  ls "$SCRATCH/proby-$LANG_CODE" | grep ЛИСТ | sed "s|^|$SCRATCH/proby-$LANG_CODE/|"
}

do_kusok() {  # его правило 16.12: сначала ПЕРВАЯ МИНУТА файлом, полный прогон — после его «да»
  local scenes="${ARG:-01,02,03,04}"; local to="${ARG4:?куда класть файл (папка СВОЙ-МОНТАЖ на D:)}"
  local json; json="$(python3 -c "import json,sys; print(json.dumps(sys.argv[1].split(',')))" "$scenes")"
  say "кусок $LANG_CODE: сцены $scenes"
  run_and_wait -f scenes="$json" -f workers=4 -f sborka=self -f otrezok="$scenes" -f sources="$SOURCES" -f lang="$LANG_CODE"
  rm -rf "$SCRATCH/kusok-$LANG_CODE"; gh run download "$RUN_ID" -R "$REPO" -n olga-film -D "$SCRATCH/kusok-$LANG_CODE"
  local up; up="$(echo "$LANG_CODE" | tr '[:lower:]' '[:upper:]')"
  cp "$SCRATCH/kusok-$LANG_CODE/film.mp4" "$to/ПРОБА-$DAY-$up-сцены-${scenes//,/-}.mp4"
  say "ГОТОВО: $to/ПРОБА-$DAY-$up-сцены-${scenes//,/-}.mp4 (прогон $RUN_ID)"
}

do_full() {
  local to="${ARG:?куда класть файл (папка СВОЙ-МОНТАЖ на D:)}"
  say "полный прогон $LANG_CODE"
  run_and_wait -f scenes="$(scene_ids)" -f workers=4 -f sborka=self -f otrezok="" -f sources="$SOURCES" -f lang="$LANG_CODE"
  rm -rf "$SCRATCH/film-$LANG_CODE"; gh run download "$RUN_ID" -R "$REPO" -n olga-film -D "$SCRATCH/film-$LANG_CODE"
  local up; up="$(echo "$LANG_CODE" | tr '[:lower:]' '[:upper:]')"
  mkdir -p "$to/проверка/$LANG_CODE"
  cp "$SCRATCH/film-$LANG_CODE/film.mp4" "$to/ОЛЬГА-ДАЙДЖЕСТ-$DAY-$up.mp4"
  cp "$SCRATCH/film-$LANG_CODE"/listy/* "$to/проверка/$LANG_CODE/" 2>/dev/null || true
  say "ГОТОВО: $to/ОЛЬГА-ДАЙДЖЕСТ-$DAY-$up.mp4 (прогон $RUN_ID)"
  tail -3 "$to/проверка/$LANG_CODE/LUFS.txt" 2>/dev/null || true
}

case "$CMD" in
  dub) do_dub ;;
  check) do_check ;;
  proby) do_proby ;;
  kusok) do_kusok ;;
  full) do_full ;;
  all) do_dub; do_check; do_full ;;
  *) echo "команда: dub|check|proby|full|all"; exit 1 ;;
esac
