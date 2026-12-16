# Kindle 端設定（越獄後）

裝置：Kindle Paperwhite 第 10 代（PW4），韌體 5.18.1.1.1。以下步驟**未在這部機實測**，越獄後逐步測試。

## 1. 越獄
- 用 Sanctuary：https://kindlemodding.org/jailbreaking/Sanctuary/ （先用 Jailbreaking Wizard 確認型號及韌體）。
- 越獄前用填充檔把空間填至約 70 MB，完成後刪除填充檔及根目錄的 `.bin` 更新檔。
- 之後按 kindlemodding.org 的 "What's Next" 安裝 KUAL 及 MRPI。

## 2. 安裝 kindle-dash
1. 下載 https://github.com/pascalw/kindle-dash/releases 最新版，解壓。
2. 用 USB 把解壓出來的資料夾複製到 Kindle：`/mnt/us/dashboard/`（USB 模式下即根目錄的 `dashboard` 資料夾）。
3. 用本 repo `kindle/local/` 內的 `env.sh` 及 `fetch-dashboard.sh` 覆蓋 `dashboard/local/` 內的同名檔案。
4. 把 release 內 `KUAL/kindle-dash` 資料夾複製到 Kindle 的 `extensions/`。
5. 退出 USB，在 Kindle 確認已連接家中 Wi-Fi，關掉前燈（亮度調到 0）。
6. 開 KUAL → kindle-dash → Start。

## 3. 排程（平衡）
- Kindle：每日 07:05 至 21:35，每 30 分鐘下載一次（:05 及 :35），晚上顯示休眠畫面並保持 suspend。
- 伺服器：GitHub Actions 每 15 分鐘產生新圖（05:00–22:59 UTC，涵蓋英國夏令時間）。

## 4. 已知風險 / 待測
- kindle-dash 作者只在 Kindle 4 測試過。它的 `dash.sh` 用 `/sys/devices/platform/mxc_rtc.0/wakeup_enable` 設定喚醒，PW4 未必有這個路徑。
  如果 `dashboard/logs/dash.log` 出現找不到該檔案的錯誤，把 `dash.sh` 中 `rtc_sleep` 的喚醒一行改為：
  `echo 0 > /sys/class/rtc/rtc0/wakealarm; echo "+$duration" > /sys/class/rtc/rtc0/wakealarm`
- 先試行一星期，每日記下電量（`dash.log` 每次喚醒都會記錄 `Battery level`），再調整頻率。
- 停止：KUAL → kindle-dash → Stop，或長按電源鍵重啟。
