#!/bin/bash
# 全部のテストを順に回す(10分ほど)。必要なもの: node、python3、playwright(chromium)、Pillow
cd "$(dirname "$0")"
python3 cfserve.py ../.. 8123 plain & SV=$!; trap "kill $SV" EXIT; sleep 1
echo "== ルールの場面別";   node scen.js
echo "== 自動対局";         node fuzz.js 300 $RANDOM A
echo "== 起動直後の画面";   python3 early.py
echo "== 押した反応";       python3 press.py
echo "== 画面の操作";       python3 ui2.py
echo "== 設定・音・見た目"; python3 ui3.py
echo "== 画面サイズ";       python3 ui1.py
echo "== 極端な場面";       python3 breakui.py
echo "== 手牌が動かないか"; python3 stable.py
echo "== iPhoneを横にした案内"; python3 turn.py
echo "== 閉じて開き直す";   python3 reopen.py
echo "== でたらめ操作";     python3 monkey.py $RANDOM 60
echo "== オフラインと更新"; python3 mig.py cr
