# Time Tracker — Android APK project

This repository contains the Kivy/Python source for the Time Tracker Android app.

## Features in this starter version
- Hourly activity entry with one record per hour.
- Editing an existing hour by saving over it.
- Daily category totals, percentages, and text bars.
- Current-week vs previous-week comparison.
- Add categories; categories used by saved entries cannot be deleted.
- Local SQLite database stored in the app's private Android data directory.

## Build an APK using GitHub Actions
1. Create a GitHub account if needed.
2. Create a new repository named `time-tracker`.
3. Upload all files from this project, including `.github/workflows/build-apk.yml`.
4. Open the repository's **Actions** tab.
5. Select **Build Android APK** and press **Run workflow** (or push to `main`).
6. When the workflow finishes, open its run and download the `time-tracker-debug-apk` artifact.
7. Extract the ZIP and install the APK on Android. Android may ask you to allow installation from that source.

## Build locally on Linux
Install Buildozer and its Android build dependencies, then run:
```bash
buildozer android debug
```
The APK will be created in `bin/`.

## Important
- The GitHub Actions workflow creates a **debug APK** for testing and sharing.
- Before public store release, create a signed release build and test on multiple Android versions/devices.
- This project does not upload activity data to any server.
