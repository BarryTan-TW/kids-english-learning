# 開發文件

「音音的發音大冒險」的規劃與接手文件。遊戲介紹和玩法請看[專案 README](../README.md)。

> 這些文件是 2026-12-30 依對話紀錄和現有程式**事後整理**的，不是開發當時的原稿。
> 標示「使用者指定」的是使用者明確提出的要求，其餘是開發時的決定，都可以再改。

| 文件 | 內容 | 什麼時候看 |
|---|---|---|
| [plan.md](plan.md) | 目前狀態、已完成、待確認、可考慮的下一步 | 每次開工先看 |
| [user-stories.md](user-stories.md) | 使用者故事、驗收條件、E2E 對應 | 想知道功能為什麼存在 |
| [spec.md](spec.md) | 遊戲規則、題型、計分、存檔格式 | 要改行為之前 |
| [development.md](development.md) | 環境、指令、改內容的步驟、已知的坑 | 要動手改的時候 |
| [adr/](adr/README.md) | 重要技術決定和理由 | 想推翻某個做法之前 |

## 接續開發

1. 看 [plan.md](plan.md)，選定要做的事。
2. 改 `src/`，不要直接改 `index.html`。
3. 執行 `python3 src/build.py`，再跑 Chrome 和 Firefox 的 E2E。
4. 行為有變就更新 spec 和 user stories；換了重要做法就新增一份 ADR；最後更新 plan。

如果由 AI 助手接手，可以直接說：「先讀 `docs/README.md` 和 `docs/plan.md`，再繼續開發。」
