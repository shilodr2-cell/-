[app]
title = PyRunner
package.name = pyrunner
package.domain = org.pyrunner
source.dir = .
source.include_exts = py,txt
version = 1.0
requirements = python3,kivy,android

orientation = portrait
android.api = 33
android.archs = arm64-v8a
android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,INTERNET

[buildozer]
log_level = 2
warn_on_root = 1
