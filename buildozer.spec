
[app]
title = Time Tracker
package.name = timetracker
package.domain = org.timetracker

source.dir = .
source.include_exts = py,kv,png,jpg,atlas,ttf

version = 1.0.0

requirements = python3,kivy,arabic-reshaper,python-bidi

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 23
android.ndk = 27b
android.archs = arm64-v8a, armeabi-v7a

android.permissions =
android.accept_sdk_license = True

p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
