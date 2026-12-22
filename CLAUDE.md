# ひとり麻雀 のメモ

## 保存名
- 確認済み：保存名は `hitori-mahjong.`（set・game・rec）。2026-12 に `mj.` から変えた。初回だけ写して `hitori-mahjong.moved` の印を付ける
- Service Worker の保存名は `hitori-mahjong-` と番号。古い分は、この名前と前の版の `mahjong-` と8桁の番号に一致するものだけ消す

## 直し方
- `index.html`・`sw.js`・`manifest.json` は `tools/` から作ったもの。直接直さず、`tools/` を直して `python3 tools/build.py` を実行する
- 反映の前に `tools/tests/run_all.sh` を回す。くわしくは `tools/README.md`
