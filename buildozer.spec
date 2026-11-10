[app]
title = Calculator
package.name = calculator
package.domain = org.calcapp
source.dir = .
source.include_exts = py,png,jpg,kv
version = 0.1
requirements = python3,kivy,sqlite3
orientation = portrait
fullscreen = 0
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True

android.api = 33
android.minapi = 24
android.ndk = 25b
android.ndk_api = 24
android.skip_ant = 1
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
