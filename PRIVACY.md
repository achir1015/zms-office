# 隱私說明 Privacy policy

[English](#english)

## 中文

本程式沒有廣告、沒有使用統計，也不會把您的資料傳給開發者。

**只留在這台電腦的資料**：程式內的帳號（密碼只存雜湊值）、文件清單、版本記錄、操作紀錄、巨集、設定，以及您輸入的 AI 服務金鑰。這些資料存在內建的 MariaDB 與程式的資料夾，金鑰沒有另外加密，請保護好您的 Windows 帳號。文件本身放在「文件」資料夾裡的「資料助秘文件office彙整」，或您指定的資料夾。線上版與手機版的資料存在該裝置的瀏覽器空間裡。

**AI 助理**：只有在您按下 AI 的動作或「送出」時，程式才會把您的問題，以及您選取的內容（或整份文件，看您的選擇）直接送到您選的 AI 服務。預設的服務是 Pollinations（免費、不用金鑰）。送出去的內容適用該服務的隱私權政策。機密文件請不要使用線上的 AI 服務；改選「Ollama（本機）」時，內容不會離開這台電腦。不使用 AI 助理，就不會送出任何文件內容。iPhone／iPad 的 App Store 版在第一次把內容送到某個 AI 服務之前，會先說明並徵求您同意；不同意就不會送出。

**會連線的外部主機**

| 時機 | 主機 | 對方看得到什麼 | 怎麼避免 |
| --- | --- | --- | --- |
| 使用 AI 助理、AI 畫流程圖、AI 產生簡報 | 您選的服務：text.pollinations.ai、generativelanguage.googleapis.com、api.groq.com、openrouter.ai、api.anthropic.com、api.openai.com、api.deepseek.com、api.mistral.ai，或您自訂的網址 | 您的問題與送出的內容、IP 位址、您的金鑰 | 不使用 AI，或改用 Ollama（本機） |
| 一般版按「檢查更新」、下載新版 | api.github.com、github.com | IP 位址、程式名稱 | 不按就不會連線。Microsoft Store 版與 App Store 版由商店更新，不會連線檢查 |
| 按說明、取得金鑰、回報不當內容等連結 | 該連結的網站 | IP 位址、瀏覽器資訊 | 不按就不會連線 |
| 執行您自己寫或貼上的巨集 | 巨集裡寫的網址 | 依巨集內容 | 只執行您信任的巨集 |
| 使用線上版 | achir1015.github.io（GitHub Pages） | IP 位址、瀏覽器資訊 | 不使用線上版 |

文書、試算表、簡報、PDF 與流程圖的編輯和轉檔都在這台電腦上完成，不需要網路，也不會上傳檔案。

您自己把程式接上 AI 工具（MCP）時，那個工具看得到您請它讀取的文件，適用該工具的隱私權政策。

**刪除資料**：一般版解除安裝不會刪除資料，請自行刪除 `%LOCALAPPDATA%\ZMSOffice`（Mac 是 `~/Library/Application Support/ZMSOffice`）。Microsoft Store 版相反：移除程式時，Windows 會一併刪除帳號、文件清單、設定和金鑰，請先備份。兩種版本都不會刪除「文件」資料夾裡的檔案。手機版（iPhone／iPad、Android）的文件與設定都在 App 裡，刪除 App 就會一併刪除，請先用「備份與還原」備份。

有問題請到 [GitHub Issues](https://github.com/achir1015/zms-office/issues) 提出。

## English

This program has no advertising and no usage analytics, and it does not send your data to the developer.

**Kept on this computer only:** the accounts inside the program (passwords are stored as hashes), the document list, version history, activity log, macros, settings, and any AI service keys you enter. They are stored in a local MariaDB database and the program's data folder. Keys are not separately encrypted, so please protect your Windows account. The documents themselves are in the "資料助秘文件office彙整" folder inside your Documents folder, or in a folder you choose. The web and mobile versions keep their data in browser storage on that device.

**AI assistant:** only when you press an AI action or Send, the program sends your question and the content you selected (or the whole document, if you choose that) directly to the AI service you picked. The default service is Pollinations, which is free and needs no key. That service's privacy policy applies to what you send. Do not use online AI services for confidential documents. With "Ollama (local)", the content does not leave this computer. If you do not use the AI assistant, no document content is sent anywhere. The App Store version for iPhone and iPad explains this and asks for your consent before it sends content to an AI service for the first time; nothing is sent if you decline.

**External hosts contacted**

| When | Host | What the host can see | How to avoid it |
| --- | --- | --- | --- |
| Using the AI assistant, AI diagrams or AI slides | The service you chose: text.pollinations.ai, generativelanguage.googleapis.com, api.groq.com, openrouter.ai, api.anthropic.com, api.openai.com, api.deepseek.com, api.mistral.ai, or your own address | Your question and the content sent, IP address, your key | Do not use AI, or use Ollama (local) |
| Pressing "Check for updates" or downloading an update in the regular version | api.github.com, github.com | IP address, program name | Not contacted unless pressed. The Microsoft Store and App Store versions are updated by the stores and do not make this check |
| Opening links such as help, getting a key, or reporting inappropriate content | The linked site | IP address, browser information | Not contacted unless pressed |
| Running a macro you wrote or pasted | Addresses in the macro | Depends on the macro | Run only macros you trust |
| Using the web version | achir1015.github.io (GitHub Pages) | IP address, browser information | Do not use the web version |

Editing and converting documents, spreadsheets, presentations, PDFs and diagrams happens on this computer. It needs no network and uploads no files.

If you connect the program to an AI tool yourself (MCP), that tool can see the documents you ask it to read, under that tool's privacy policy.

**Deleting your data:** uninstalling the regular version keeps your data. Delete `%LOCALAPPDATA%\ZMSOffice` yourself to remove it (on a Mac, `~/Library/Application Support/ZMSOffice`). The Microsoft Store version is different: Windows deletes the accounts, document list, settings and keys when you uninstall it, so make a backup first. Neither version deletes the files in your Documents folder. In the mobile versions (iPhone, iPad, Android) documents and settings are stored inside the app and are deleted with it, so make a backup first.

Questions: [GitHub Issues](https://github.com/achir1015/zms-office/issues).
