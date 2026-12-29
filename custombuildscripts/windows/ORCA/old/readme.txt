How to create a virtual image for compiling the exe/zip (windows)

# Example for windows xx

Create a windows 10 image

Create some subfolders which points to some ORCA folder
* c:\media\Master
* c:\media\snapshots
* c:\media\secrets
* c:\media\upload

For my setup:

mklink /D c:\media\Master e:\CTPrivat\Orca\Development\ORCA\Master
mklink /D c:\media\snapshots e:\CTPrivat\Orca\Development\snapshots
mklink /D c:\media\secrets e:\CTPrivat\Orca\Development\secrets
mklink /D c:\media\upload e:\CTPrivat\Orca\Development\ORCA\Deployment

* \media\secrets should point to a folder where to store the secrets

Folder contents:
\media\Master:
    should point to the (Github) Master folder of Orca files
\media\snapshots:
    should point to a folder to find the buildozer version to use as a zip file
    This is tested for buildozer version
\media\secrets:
    should point to a folder containing the secrets.txt for passwords, etc
\media\upload:
    should point to a folder to store the compiled app


adjust the path to your python installation
set PYTHONDIR=C:\Development\Python311