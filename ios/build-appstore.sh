#!/bin/bash
# App Store 版封存（ZMS_STORE=YES：不檢查更新、不開安裝頁、使用 AI 前先取得同意）。上傳用 upload-appstore.sh。
# 在 Mac 的終端機視窗執行：osascript ios/run-in-terminal.applescript "bash ~/Developer/zms-office/ios/build-appstore.sh"
# 同一版本重新上傳：ZMS_BUILD=904 bash ios/build-appstore.sh
# 進度 ios/build/store.log，完成會留下 ios/build/store.done（ok 或 fail）
cd "$(dirname "$0")"
export PATH=/usr/local/bin:/opt/homebrew/bin:$PATH
mkdir -p build
rm -f build/store.done
exec > >(tee build/store.log) 2>&1
set -o pipefail
fail() { echo "fail" > build/store.done; exit 1; }
[ "$(sips -g hasAlpha ZMSOffice/Assets.xcassets/AppIcon.appiconset/icon-1024.png | awk '/hasAlpha/{print $2}')" = no ] || { echo "圖示有透明色版，App Store 會退回：先執行 tools/make_icon.py"; fail; }
bash sync.sh || fail
A=build/ZMSOffice-store.xcarchive
rm -rf "$A"
xcodebuild -project ZMSOffice.xcodeproj -scheme ZMSOffice -configuration Release -destination 'generic/platform=iOS' \
  -archivePath "$A" -allowProvisioningUpdates ZMS_STORE=YES archive | grep -E 'error|warning: .*sign|ARCHIVE' || fail
P="$A/Products/Applications/ZMSOffice.app"
[ -f "$P/PrivacyInfo.xcprivacy" ] || fail
[ "$(plutil -extract ZMSStore raw "$P/Info.plist")" = YES ] || fail
# 出口合規由使用者在 App Store Connect 本人回答，不可在這裡預先填答案
if plutil -extract ITSAppUsesNonExemptEncryption raw "$P/Info.plist" >/dev/null 2>&1; then echo "Info.plist 含出口合規的預設答案"; fail; fi
echo "build $(plutil -extract CFBundleVersion raw "$P/Info.plist")"
echo "ok" > build/store.done
