@echo off
pushd "%~dp0"
python -m src.assembler %*
set "status=%errorlevel%"
popd
exit /b %status%
