robocopy "%ORCADIR%\ORCA\Master" "%SOURCEDIR%" /E /NFL /NDL  /XD  "%ORCADIR%\ORCA\Master\src\resources\tvlogos" >> %LOGFILE%
robocopy "%SNAPSHOTDIR%" "%SNAPSHORTDIRDEST%" /E /NFL /NDL   >> %LOGFILE%
