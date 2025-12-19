#!/bin/bash

# 自动终止face_unlock进程的脚本

echo "正在查找并终止face_unlock相关进程..."

# 查找所有face_unlock进程ID
PIDS=$(ps aux | grep -i face_unlock | grep -v grep | awk '{print $2}')

if [ -z "$PIDS" ]; then
    echo "未找到face_unlock相关进程"
    exit 0
fi

echo "找到进程ID: $PIDS"

# 终止所有找到的进程
for PID in $PIDS; do
    echo "终止进程 $PID"
    kill -15 $PID 2>/dev/null
done

# 验证是否已终止
REMAINING=$(ps aux | grep -i face_unlock | grep -v grep)
if [ -z "$REMAINING" ]; then
    echo "所有face_unlock进程已成功终止"
else
    echo "警告：以下进程可能未被终止："
    echo "$REMAINING"
fi
