# ORCA Release Notes

## 7.0.0 (Geneva)

Changes since 6.0.0. This includes the changes of 6.3.0, which was published without release notes.

### Upgrade notes

- On the first start, ORCA asks to update all installed components and needs an internet connection for this. If the update of the ORCA components fails, ORCA closes and tries again on the next start.
- The `telnet` interface and its codesets have been removed. Please use `telnet2`. There is no telnet2 codeset for RASPBMC and WD LIVE TV.
- For authors of definitions:
  - The actions `sleepinterfaces`, `resumeinterfaces`, `sleepscripts` and `resumescripts` have been replaced by actions for single interfaces and scripts (see below).
  - Some standard actions have been renamed, e.g. `Fkt WaitForDeviceReady` to `app_WaitForDeviceReady` and `gotointerfacesettingspage` to `app_gotointerfacesettingspage`.
  - `Update Page Clocks` and `Update Page Dates` have been removed.
- The interface setting "DisconnectInterFaceOnSleep" has been replaced by separate settings for pause, resume and restore.

### New

- **Amazon Alexa**: unofficial interface to send text commands to Echo devices, including a demo definition. Requires a login to your Amazon account.
- **LG webOS TVs**: control via websocket, with codeset, helper script and a template for the mediaplayer wizard.
- **Velux**: definition to control Velux shutters with the Velux Active KIX 300.
- **Android ADB**: ORCA creates its own key and shows a waiting page until the connection has been confirmed on the device.
- **Pause and resume**: configurable per interface, optionally with details on the screen.
- **Scripts**: timer messages and detection of missed resume events.
- **Actions**: `createactionlist`, `raisetrigger`, `parseresult`, `setglobalvar`, `setloglevel`, `executegithubcommand`, and pause, resume, restore and deinit for single interfaces and scripts.

### Changed

- The ORCA repository is now hosted on GitHub. The first repository entry is always the ORCA repository.
- ORCA remembers the source of each installed component. Components from other sources that are not available keep their installed version.
- The TV logos are no longer part of the source code on GitHub. As before, ORCA loads them ready to use from the ORCA repository.
- The Velux interface uses the Python module [veluxtinyapi](https://github.com/thica/veluxtinyapi), which now has its own GitHub repository. ORCA loads it together with the interface.
- Wake on LAN also sends to the subnet broadcast address of each network interface.
- The number of retries can be set for more interfaces.
- New build scripts for Android, Linux (AppImage) and Windows.

### Fixed

- Android: ORCA no longer freezes when a sound is played during a video with audio.
- The standard action `Send Close CD` sent a wrong command.
- Velux interface: an invalid position no longer closes the shutter, commands still work after the login has expired, all homes are loaded and failed commands are reported as errors.
