# Compatibility launcher for the original PowerShell command.
param([switch]$OpenChat, [switch]$SelfTest, [switch]$ChatTest)
if ($SelfTest -or $ChatTest) {
    Push-Location $PSScriptRoot
    try { & .\.venv\Scripts\python.exe -m unittest discover -s tests -p test_desktop.py }
    finally { Pop-Location }
    exit $LASTEXITCODE
}
Start-Process -FilePath (Join-Path $PSScriptRoot '.venv\Scripts\pythonw.exe') -WorkingDirectory $PSScriptRoot -ArgumentList 'queen_desktop.py'
