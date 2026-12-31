# 音音的發音大冒險 | Yinyin's Pronunciation Adventure

[中文](#中文) | [English](#english)

---

## 中文

給台灣國小學生的英文發音練習遊戲。跟著音音打倒「靜音獸」，找回英文的聲音！

免安裝、不用網路，用瀏覽器打開一個檔案就能玩。

### 特色

- **5 個世界、15 關、112 個單字**：從字母的聲音，一路練到台灣學生容易搞混的 th／s、v／w、l／r
- **切字發音教學**：把單字切成一個一個的聲音，由慢到快拼起來
- **KK 音標、中文意思**和發音小提示
- **錄音比對**：錄下自己的聲音，和示範接著聽
- **排行榜與進度**：依名字分開記錄，下次可以接著玩

### 開始玩

1. 用瀏覽器打開 `index.html`（點兩下即可）。
2. 首頁會先顯示排行榜。輸入名字，按「✨ 開始冒險」。
3. 在地圖選一關，先聽單字、看提示，再按「⚔️ 開始挑戰」。

已在電腦版 Chrome 和 Firefox 測試過，其他瀏覽器尚未測試。要分享給別人，只需要給 `index.html` 這一個檔案。

### 每關怎麼玩

每關 10 題：

| 題型 | 題數 | 玩法 |
|---|---|---|
| 聽音選字 | 4 | 聽聲音，選出正確的單字 |
| 聽音填空 | 2 | 聽聲音，選出缺少的字母 |
| 聽音辨別 | 2 | 判斷兩個聲音一不一樣（第一個世界是聽音選圖） |
| 跟讀 | 2 | 錄下自己的聲音，和示範比較後自己評分 |

- **🔊 再聽一次、🐢 慢慢聽**：可以重複聽，不扣分
- **鍵盤 1～4**：可以直接選答案
- **沒有麥克風**：大聲唸 3 次，再按「沒有麥克風？我已經大聲唸了 3 次」

### 計分

- 答對得 10 分，連續答對每題再多加 2 分，最多加 10 分
- 跟讀題完成就得 5 分，自評不影響分數和星星
- 星星看 8 題選擇題：全對 3 顆，對 6～7 題 2 顆，對 4～5 題 1 顆
- 至少 1 顆星就過關，並解鎖下一關
- 總分是每一關最高分的總和

### 切字發音教學

在關卡學習頁、答題後的說明、跟讀題或結算頁，按 ✂️ 按鈕打開。

- 上方會列出單字，點哪個就練哪個
- 點每一塊，聽那個聲音。藍色是子音，粉紅色是母音，灰色不發音
- 多音節的字會分成音節，可以邊唸邊拍手
- 按「▶ 一步一步教我」，從分開唸到連成整個字

### 進度管理

| 想做的事 | 按鈕 | 結果 |
|---|---|---|
| 暫停 | 答題中的「⏸ 休息」 | 回到地圖，進度會保留 |
| 重玩這一關 | 答題中的「↺ 重來」 | 從第 1 題開始，最高分和星星保留 |
| 接著玩 | 排行榜的「▶ 繼續」 | 接續上次的進度 |
| 全部重來 | 排行榜的「↺ 重新開始」 | 這個名字的分數和進度全部歸零 |
| 刪除名字 | 排行榜的「🗑 刪除」 | 刪除這個名字和紀錄，無法復原 |

### 給老師和家長

- 紀錄只存在這台電腦的這個瀏覽器裡，換電腦或換瀏覽器不會跟著過去。
- 清除瀏覽器資料會刪掉紀錄；移動檔案或改檔名，也可能讀不到原本的紀錄。
- 無痕模式關閉後，紀錄會消失。
- 錄音不會存檔，也不會傳出去。
- 遊戲不會自動判斷孩子唸得準不準，跟讀題由孩子自己評分，建議大人陪著聽。
- 示範發音是電腦合成的美式發音，用語音辨識模型檢查過，但沒有經過真人逐一審聽。上課使用前請先抽聽。

### 常見問題

- **沒有聲音**：檢查電腦音量，以及瀏覽器分頁是否靜音，再按「🔊 再聽一次」。
- **不能錄音**：允許瀏覽器使用麥克風，或改用「大聲唸 3 次」。
- **進度不見了**：確認用的是同一台電腦、同一個瀏覽器，檔案也在同一個位置。

### 修改遊戲

只是要玩的話，可以略過這一段。`index.html` 是自動產生的，請修改 `src/` 裡的檔案，再執行：

```bash
python3 src/build.py
```

| 檔案 | 內容 |
|---|---|
| `src/game.html` | 遊戲畫面、關卡和規則 |
| `src/words.json` | 單字、KK 音標、中文、圖示 |
| `src/splits.json` | 切字資料 |
| `src/audio.json`、`src/phonemes.json` | 單字和單音的音檔 |
| `src/build_audio.py`、`src/build_phonemes.py` | 產生音檔（所需套件和模型見 `src/voice.py`） |
| `src/e2e.mjs` | 端到端測試，需要 Playwright |

```bash
node src/e2e.mjs <裝有 Playwright 的資料夾> chromium
node src/e2e.mjs <裝有 Playwright 的資料夾> firefox
```

---

## English

An English pronunciation game for elementary school students in Taiwan. Join Yinyin, defeat the Silence Monsters and win back the sounds of English!

No installation and no internet needed: just open one file in a browser. The game interface is in Traditional Chinese.

### Features

- **5 worlds, 15 stages, 112 words**: from letter sounds up to pairs that students in Taiwan often mix up, such as th/s, v/w and l/r
- **Word-splitting lessons**: break a word into its sounds, then blend them from slow to fast
- **KK phonetic symbols, Chinese meanings** and pronunciation tips
- **Record and compare**: record your voice and hear it right after the model
- **Ranking and progress**: saved separately for each name, so you can continue next time

### Getting started

1. Open `index.html` in a browser (just double-click it).
2. The ranking appears first. Type a name and press 「✨ 開始冒險」 (Start the adventure).
3. Pick a stage on the map, listen to the words, read the tip, then press 「⚔️ 開始挑戰」 (Start the challenge).

Tested in Chrome and Firefox on a computer; other browsers have not been tested. To share the game, `index.html` is the only file you need to give.

### How a stage works

Each stage has 10 questions:

| Type | Count | What to do |
|---|---|---|
| Listen and choose | 4 | Listen, then choose the correct word |
| Fill in the blank | 2 | Listen, then choose the missing letters |
| Compare sounds | 2 | Decide whether two sounds are the same (in the first world, choose the picture instead) |
| Read aloud | 2 | Record yourself, compare with the model, then rate yourself |

- **🔊 再聽一次 (Listen again), 🐢 慢慢聽 (Listen slowly)**: use them as often as you like, with no penalty
- **Keys 1–4**: choose an answer from the keyboard
- **No microphone**: say the word aloud 3 times, then press 「沒有麥克風？我已經大聲唸了 3 次」 (No microphone? I said it aloud 3 times)

### Scoring

- A correct answer earns 10 points. Each further correct answer in a row adds 2 more, up to 10 extra
- Completing a read-aloud question earns 5 points; the self-rating does not affect points or stars
- Stars depend on the 8 multiple-choice questions: all correct for 3 stars, 6–7 for 2, 4–5 for 1
- At least 1 star clears the stage and unlocks the next one
- The total score is the sum of the best score from each stage

### Word-splitting lessons

Press a ✂️ button on the stage's study page, in the explanation after an answer, in a read-aloud question or on the results page.

- The words are listed at the top; tap any one to practice it
- Tap a tile to hear its sound. Blue is a consonant, pink is a vowel and gray is silent
- Longer words are also split into syllables, so you can clap along
- Press 「▶ 一步一步教我」 (Teach me step by step) to go from separate sounds to the whole word

### Managing progress

| To do this | Button | Result |
|---|---|---|
| Pause | 「⏸ 休息」 (Rest) during a stage | Returns to the map and keeps your progress |
| Restart this stage | 「↺ 重來」 (Restart) during a stage | Starts again from question 1; best score and stars are kept |
| Continue | 「▶ 繼續」 (Continue) in the ranking | Picks up where you left off |
| Start over completely | 「↺ 重新開始」 (Start over) in the ranking | Clears all scores and progress for that name |
| Delete a name | 「🗑 刪除」 (Delete) in the ranking | Deletes the name and its records; this cannot be undone |

### For teachers and parents

- Records are kept only in this browser on this computer. They do not follow you to another computer or browser.
- Clearing browser data deletes the records. Moving or renaming the file may also make existing records unavailable.
- Records made in a private window disappear when it is closed.
- Recordings are never saved or sent anywhere.
- The game does not judge pronunciation automatically. Children rate themselves on read-aloud questions, so it helps to have an adult listen along.
- The model voice is computer-generated American English. It was checked with a speech recognition model, but nobody has listened to every clip. Please sample some before using it in class.

### Troubleshooting

- **No sound**: check the computer volume and whether the browser tab is muted, then press 「🔊 再聽一次」 (Listen again).
- **Cannot record**: allow the browser to use the microphone, or say the word aloud 3 times instead.
- **Progress is missing**: make sure you are using the same computer and browser, with the file in the same place.

### Modifying the game

Skip this part if you only want to play. `index.html` is generated, so edit the files in `src/` and then run:

```bash
python3 src/build.py
```

| File | Contents |
|---|---|
| `src/game.html` | Game screens, stages and rules |
| `src/words.json` | Words, KK symbols, Chinese meanings and icons |
| `src/splits.json` | Word-splitting data |
| `src/audio.json`, `src/phonemes.json` | Audio for words and single sounds |
| `src/build_audio.py`, `src/build_phonemes.py` | Generate the audio (required packages and models are listed in `src/voice.py`) |
| `src/e2e.mjs` | End-to-end test; needs Playwright |

```bash
node src/e2e.mjs <folder with Playwright installed> chromium
node src/e2e.mjs <folder with Playwright installed> firefox
```
