[app]

title = My Toolkit Pro

package.name = mytoolkitpro
package.domain = org.kandotakingstone

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt

version = 0.1

# ssl REMOVED - openssl already provides it
requirements = python3,kivy,yt-dlp,openssl,certifi,sqlite3

orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[app:android]

android.permissions = INTERNET,ACCESS_NETWORK_STATE,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

android.api = 33
android.minapi = 24
android.ndk = 25b
android.sdk = 33

android.archs = arm64-v8a

android.accept_sdk_license = True

android.allow_backup = True
