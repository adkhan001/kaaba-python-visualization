@echo off
blender --background --python kaaba_scene.py
if errorlevel 1 exit /b %errorlevel%
