[app]

title = NutriDOB
package.name = nutridob
package.domain = org.anganwadi

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ttf

version = 0.1

requirements = python3,kivy==2.3.2,six,python-dateutil

orientation = portrait
fullscreen = 0

android.permissions = INTERNET

android.api = 36
android.minapi = 21
android.ndk = 29

android.archs = arm64-v8a

android.accept_sdk_license = True

p4a.branch = develop


[buildozer]

log_level = 2
warn_on_root = 0
