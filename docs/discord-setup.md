# Discord 工作區建設計劃

> ⚠️ **Status:** On Hold - 優先級較低，等待未來需要多Agent協作時再啟用

## 📋 目標

建立一個集中化的 AI 團隊工作區，讓 Lence CEO 可以透過 Discord 與各 Agent 溝通，並留下完整的過程紀錄。

---

## 🎯 預期架構

```
🤖 AI 團隊工作區 (Discord Server)
│
├── 📢 #announcements (公告)
│   └── Lence 發布重要指令
│
├── 👑 #ceo-commands (CEO 指令)
│   └── Lence 下達任務
│
├── 🔍 #research-orı (研究報告)
│   └── Ori (Research Agent) 產出趨勢報告
│
├── ✍️ #content-output (內容產出)
│   └── Content Agent 產出的文案/圖片
│
├── 🛠️ #builder-alex (建設進度)
│   └── Alex (Builder Agent) 建設進度
│
├── 📊 #analytics (數據分析)
│   └── Analytics Agent 分析報告
│
└── 📝 #tasks (任務列表)
    └── 任務狀態追蹤
```

---

## 🔧 第一部分：Discord Bot 設定

### Step 1: 啟用 Message Content Intent

1. 前往 [Discord Developer Portal](https://discord.com/developers/applications)
2. 選擇你的 Application（之前建立的）
3. 點擊 **Bot** 頁面
4. 找到 **Privileged Gateway Intents**
5. 啟用 **Message Content Intent** ✅

### Step 2: 邀請機器人到伺服器

1. 點擊 **OAuth2** → **URL Generator**
2. 勾選：
   - `bot`
   - `applications.commands`
3. 在 **Bot Permissions** 勾選：
   - View Channels
   - Send Messages
   - Read Message History
   - Embed Links
   - Attach Files
4. 複製產生的 URL
5. 在瀏覽器打開，選擇你的伺服器 → 點擊「繼續」

### Step 3: 啟用 Developer Mode

1. 打開 Discord
2. 點擊用戶設定（齒輪圖示）→ 進階 → 開發者模式 ✅
3. 右鍵伺服器圖示 → 複製伺服器 ID
4. 右鍵自己頭像 → 複製用戶 ID

### Step 4: 完成 OpenClaw 設定

1. 設定環境變數：
```bash
openclaw config set channels.discord.server_id "YOUR_SERVER_ID" --json
openclaw config set channels.discord.user_id "YOUR_USER_ID" --json
```

2. 重啟 Gateway：
```bash
pkill -f openclaw-gateway && /opt/openclaw/start_gateway.sh
```

---

## 📂 第二部分：建立 Discord 伺服器頻道

### 頻道結構建議

| 頻道名稱 | 用途 | 權限 |
|----------|------|-------|
| #announcements | 重要公告 | 所有人可讀 |
| #ceo-commands | CEO 指令 | 機器人+管理員 |
| #research-orı | 研究報告 | 所有人可讀 |
| #content-output | 內容產出 | 所有人可讀 |
| #builder-alex | 建設進度 | 所有人可讀 |
| #analytics | 數據分析 | 所有人可讀 |
| #tasks | 任務列表 | 所有人可讀 |

### 建立頻道步驟

1. 點擊伺服器名稱旁邊的 `+`
2. 選擇「建立頻道」
3. 選擇「文字頻道」
4. 輸入頻道名稱
5. 設定權限

---

## 🔄 第三部分：通訊流程設計

### Lence → Agent 流程

```
1. Lence 在 #ceo-commands 發佈任務
2. 機器人偵測到任務
3. 喚醒對應的 Agent
4. Agent 執行任務
5. 產出結果發佈到對應頻道
```

### Agent → Agent 流程

```
1. Research Agent 在 #research-orı 發佈趨勢報告
2. Lence 審核通過
3. 發送任務給 Content Agent
4. Content Agent 在 #content-output 產出內容
5. Lence 審核
6. 發布到社群平台
```

---

## 📝 第四部分：自動化觸發設定

### 關鍵字觸發

| 關鍵字 | 觸發 Agent |
|--------|------------|
| `/research` | Ori (Research) |
| `/build` | Alex (Builder) |
| `/content` | Content Agent |
| `/analytics` | Analytics |

### 範例訊息

```
# 在 #ceo-commands 發送
/build 建立一個 AI 服務 Landing Page

# 機器人自動觸發
→ Alex 開始建設
→ 進度發佈在 #builder-alex
→ 完成後發佈在 #builder-alex + 通知 Lence
```

---

## ⚠️ 注意事項

1. **權限設定**：確保機器人有足夠權限讀寫頻道
2. **頻道分類**：可以用「分段」功能整理頻道
3. **Bot 狀態**：機器人需要保持在線狀態
4. **安全**：不要在公開頻道透露敏感資訊

---

## 📦 產出清單

- [ ] Discord Developer Portal 設定完成
- [ ] Message Content Intent 啟用
- [ ] 機器人加入伺服器
- [ ] 頻道建立完成
- [ ] OpenClaw 設定完成
- [ ] 測試通訊

---

*建立日期：2026-03-14*
