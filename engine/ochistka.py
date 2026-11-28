#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Чистка хранилища Actions после сдачи дня (его слово 28.11.2026: "просто удалить то, что
нам не нужно... после каждого дня").

Удаляет артефакты workflow-прогонов (`olga-NN`, промежуточные файлы между job'ами одного
прогона) — они одноразовые, после сборки файла не нужны. НЕ трогает релизы GitHub
(`olga-<run_id>`, `sources`) — там лежат исходные клипы, нужны для пересборки по сценам.

    GH_CONFIG_DIR=$HOME/.config/gh-lin python3 ochistka.py            # удалить всё
    GH_CONFIG_DIR=$HOME/.config/gh-lin python3 ochistka.py --run ID   # только один прогон
"""
import json
import os
import subprocess
import sys

REPO = "lin0916889227-code/olga-digest"


def gh(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit("gh %s упал: %s" % (" ".join(args), out.stderr.strip()))
    return out.stdout


def артефакты():
    страница = 1
    while True:
        d = json.loads(gh("api", "repos/%s/actions/artifacts?per_page=100&page=%d" % (REPO, страница)))
        if not d.get("artifacts"):
            return
        yield from d["artifacts"]
        страница += 1


def main():
    run_id = None
    if "--run" in sys.argv:
        run_id = sys.argv[sys.argv.index("--run") + 1]
    удалено = 0
    байт = 0
    for a in list(артефакты()):
        if run_id and str(a.get("workflow_run", {}).get("id")) != str(run_id):
            continue
        gh("api", "-X", "DELETE", "repos/%s/actions/artifacts/%s" % (REPO, a["id"]))
        удалено += 1
        байт += a["size_in_bytes"]
        print("удалён:", a["name"], "(%.1f МБ)" % (a["size_in_bytes"] / 1024 / 1024))
    print("Итого: %d артефактов, %.1f ГБ" % (удалено, байт / 1024 / 1024 / 1024))


if __name__ == "__main__":
    main()
