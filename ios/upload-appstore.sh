#!/bin/bash
# 把 build-appstore.sh 封存好的版本上傳到 App Store Connect（要先在網站建立 App；上傳前先得到使用者同意）。
# 在 Mac 的終端機視窗執行；進度 ios/build/upload.log，完成留下 ios/build/upload.done
cd "$(dirname "$0")"
rm -f build/upload.done
exec > >(tee build/upload.log) 2>&1
rm -rf build/upload
xcodebuild -exportArchive -archivePath build/ZMSOffice-store.xcarchive -exportPath build/upload -exportOptionsPlist ExportUpload.plist -allowProvisioningUpdates 2>&1 | grep -vE "^\s*$" | tail -12
grep -q "EXPORT SUCCEEDED" build/upload.log && echo ok > build/upload.done || echo fail > build/upload.done
