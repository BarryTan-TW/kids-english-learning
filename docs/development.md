# 開發指南

以下指令都在專案根目錄執行。

## 建置

```text
words.json ─┬─ build_audio.py ────▶ audio.json ────┐
splits.json ┴─ build_phonemes.py ─▶ phonemes.json ─┼─ build.py ─▶ index.html
game.html ─────────────────────────────────────────┘
```

只改畫面、規則或中文時，不用重做音檔：

```bash
python3 src/build.py
```

`build.py` 只用 Python 標準函式庫，會檢查三份單字資料的字是否一致、需要的單音是否都有。

## E2E 測試

需要 Node.js、Google Chrome（使用系統安裝的版本）和 Playwright。上次使用 Playwright 1.66.1。

```bash
mkdir -p /tmp/elw/shots
npm install --prefix /tmp/elw playwright
(cd /tmp/elw && npx playwright install firefox)
node src/e2e.mjs /tmp/elw chromium /tmp/elw/shots   # 第三個參數是截圖資料夾，可省略
node src/e2e.mjs /tmp/elw firefox
```

成功時最後一行是 `chromium E2E PASS` 或 `firefox E2E PASS`。改了畫面請一併看截圖。

## 音檔環境

只有要新增或重做發音時才需要。當時的環境已刪除，也沒有記錄 Python 套件版本，重建時會裝到最新版。

```bash
sudo apt install ffmpeg
python3 -m venv /tmp/elw/v
/tmp/elw/v/bin/pip install kokoro-onnx transformers torch soundfile
cd /tmp/elw
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

`openai/whisper-small.en` 會在第一次執行時自動下載。

```bash
/tmp/elw/v/bin/python src/build_audio.py /tmp/elw cat dog     # 只重做這幾個字
/tmp/elw/v/bin/python src/build_phonemes.py /tmp/elw æ ˋræb   # 只重做這幾個音
```

不加字或音就會全部重做，花的時間長很多。最後一行 `not confirmed`／`not fully confirmed` 是沒通過檢查的項目，要逐一處理；檔案仍會寫入，所以不能只看有沒有產生。

## 常見修改

### 修正某個字的發音

單字預設由程式自動轉成音素。如果唸法和畫面的音標不同，在 `build_audio.py` 的 `{"dog": "dˈɔɡ"}` 加上指定音素，再重做那個字。

### 換掉或新增單字

1. `words.json`：加上音標、中文、圖示。世界 1 的字一定要有圖示。
2. `splits.json`：加上切字。所有字母依序接起來要等於原字，所有音接起來要等於音標。`build.py` 不檢查這兩點。唯一例外是 `apple` 的音，因為 `ḷ` 拆成 `ə` 和 `l`。
3. `game.html` 的 `WORLDS`：在關卡的 `m` 加上單字，用 `[ ]` 標出填空題要挖掉的字母。神奇 e 寫成 `c[a_e]p`。
4. 有 `pairs:1` 的關卡，對照字必須相鄰，總數要是偶數，且至少 2 組。
5. 用到新的音節，要加進 `build_phonemes.py` 的 `SYLLABLES`；新的子音要加進 `CUT` 和 `RIMES`，新的母音要加進 `VOWELS`。
6. 重做新字和新音的音檔，建置，再跑 E2E。

不再使用的字要從 `words.json`、`splits.json` 和 `audio.json` 一起移除，否則建置會失敗。

### 增加關卡

- 地圖以「每個世界剛好 3 關」計算位置（`wi*3+si`），改關數要一併修改。
- E2E 寫死 15 關。
- **關卡 ID 由位置產生，也是存檔的 key。** 在中間插入或調換關卡，舊玩家的成績會對到錯的關卡。請加在最後面，或先寫好存檔轉換。

## 已知的坑

- **不要直接改 `index.html`**，下次建置會被覆蓋。
- **不要隨意改存檔 key 或格式**，學生的進度會消失。
- **移動或改名 `index.html`**，瀏覽器可能會把它當成另一個網站，讀不到舊紀錄。
- **Kokoro 唸很短的輸入時，開頭會多一聲「呃」。** 初版就有這個問題，語音辨識檢查沒有抓到。`voice.py` 的 `say()` 現在先唸一句話，再從停頓處切出單字。詳見 [ADR-0004](adr/0004-word-audio.md)。
- **語音辨識通過不等於好聽。** 它只能確認聽起來最像哪個字，雜音和不自然要看聲譜圖或由人來聽。
- **`ə` 和 `ʌ` 用相同方式產生**，目前聽起來一樣，是刻意簡化。
- 改 E2E 時，留意玩家是否還停在關卡中；「繼續」會直接回到題目，不會到地圖。
