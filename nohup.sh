#!/bin/bash
WORK_DIR="/home/corner/projects/auto-face-unlock"
cd "$WORK_DIR"
source "$WORK_DIR/venv_face_unlock/bin/activate"

nohup python3 face_unlock.py > /dev/null 2>&1 &
