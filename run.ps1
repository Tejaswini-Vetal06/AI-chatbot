Set-Location $PSScriptRoot
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "            Launching ChatGPT Local AI" -ForegroundColor Green
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "Directory: $(Get-Location)" -ForegroundColor Gray
Write-Host "Port: 8510" -ForegroundColor Gray
Write-Host ""
Write-Host "Starting Streamlit ChatGPT Application..." -ForegroundColor Yellow
python -m streamlit run app.py --server.port 8510
