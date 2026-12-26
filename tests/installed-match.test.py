#!/usr/bin/env python3
"""Uji deteksi aplikasi katalog yang sudah terpasang.

Jalankan: python3 tests/installed-match.test.py
Memakai data sementara agar tidak menyentuh state asli.
"""
import os
import sys
import tempfile

os.environ["ABAYOS_DATA"] = tempfile.mkdtemp(prefix="abayos-test-data-")
os.environ["ABAYOS_APPS"] = tempfile.mkdtemp(prefix="abayos-test-apps-")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import abayos  # noqa: E402

failures = 0


def check(name, cond):
    global failures
    print(("OK  " if cond else "FAIL") + " " + name)
    if not cond:
        failures += 1


nodes = [{
    "id": "local", "name": "amlogic (node utama)",
    "apps": [
        # Legacy/CasaOS: folder/app_id "bentopdf", katalog com.icewhale.bentopdf
        {"app_id": "bentopdf", "title": "BentoPDF", "name": "bentopdf",
         "project": "bentopdf", "port": 3001, "state": "running",
         "running": True, "main_running": True,
         "containers": [{"name": "bentopdf"}]},
        # Managed ABAYOS: label abayos.app = id katalog persis
        {"app_id": "org.icewhale.adminer", "title": "Adminer", "name": "adminer",
         "project": "abayos-adminer", "port": 9000, "state": "running",
         "running": True, "main_running": True,
         "containers": [{"name": "adminer"}]},
        # Multi-container legacy: tidak boleh cocok dengan PostgreSQL katalog
        {"app_id": "immich", "title": "Immich", "name": "immich",
         "project": "immich", "port": 2283, "state": "partial",
         "running": True, "main_running": True,
         "containers": [{"name": "immich"}, {"name": "immich-postgres"},
                        {"name": "immich-redis"}]},
    ],
}]

m = abayos.installed_match(
    {"id": "com.icewhale.bentopdf", "title": "BentoPDF"}, nodes)
check("BentoPDF legacy terdeteksi terpasang", bool(m) and m["port"] == 3001)
m = abayos.installed_match(
    {"id": "org.icewhale.adminer", "title": "Adminer"}, nodes)
check("Adminer managed terdeteksi terpasang", bool(m) and m["port"] == 9000)
m = abayos.installed_match(
    {"id": "org.icewhale.immich", "title": "Immich"}, nodes)
check("Immich terdeteksi terpasang", bool(m) and m["state"] == "partial")
check("PostgreSQL tidak cocok dengan immich-postgres",
      abayos.installed_match({"id": "org.icewhale.postgresql",
                              "title": "PostgreSQL"}, nodes) is None)
check("Aplikasi belum terpasang tidak cocok",
      abayos.installed_match({"id": "org.icewhale.gitea",
                              "title": "Gitea"}, nodes) is None)

sys.exit(1 if failures else 0)
