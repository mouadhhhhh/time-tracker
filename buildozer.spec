[app]
title = Time Tracker
package.name = timetracker
# Keep your current value if the app is already installed on devices
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ttf,otf,json
source.exclude_dirs = .git,.github,.buildozer,.venv,venv,bin,tests,__pycache__

version = 1.0.0

# Add sqlite3 if the app imports it; add any other third-party package it imports
requirements = python3,kivy==2.3.0,arabic-reshaper==3.0.0,python-bidi==0.4.2,six==1.16.0

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 23
android.ndk_api = 23
android.ndk = 25b
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True
android.debug_artifact = apk
# No permissions: add only what the code actually uses
# android.permissions =

p4a.bootstrap = sdl2
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
