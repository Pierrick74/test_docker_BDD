#!/bin/bash
set -e
echo "Lancement du seeding Python..."
python3 /docker-entrypoint-initdb.d/seed_runner.py
echo "Seeding termine!"
