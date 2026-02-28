#!/usr/bin/env pwsh
# 审计智能驾驶舱启动脚本 CN
param(
    [switch]$BuildOnly = $false,
    [switch]$SkipBuild = $false
)

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

Write-Host "===================================================="
Write-Host "  [CN] Audit Intelligence Cockpit - Start"
Write-Host "===================================================="
Write-Host ""

# Check dependencies
Write-Host "[*] Checking dependencies..."
$javaOk = (java -version 2>&1) -ne $null
$mvnOk = (mvn -v 2>&1) -ne $null
$npmOk = (npm -v 2>&1) -ne $null

if (-not ($javaOk -and $mvnOk -and $npmOk)) {
    Write-Host "[ERROR] Missing Java/Maven/Node.js"
    exit 1
}
Write-Host "[OK] All dependencies installed"
Write-Host ""

# Build step
if (-not $SkipBuild) {
    Write-Host "[*] Building project..."
    mvn clean package -DskipTests -q
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERROR] Build failed"
        exit 1
    }
    Write-Host "[OK] Build successful"
    
    if ($BuildOnly) {
        exit 0
    }
}

Write-Host ""
Write-Host "[*] Starting services..."
Write-Host ""

# Start backends
$backend = Start-Process -FilePath java -ArgumentList "-jar", "backend/target/backend-0.1.0.jar" -PassThru -NoNewWindow
Write-Host "[*] Backend started (PID: $($backend.Id), Port: 8080)"

Start-Sleep -Seconds 2

$dataService = Start-Process -FilePath java -ArgumentList "-jar", "data-service/target/data-service-0.1.0.jar" -PassThru -NoNewWindow
Write-Host "[*] Data Service started (PID: $($dataService.Id), Port: 8081)"

Start-Sleep -Seconds 2

$messageCenter = Start-Process -FilePath java -ArgumentList "-jar", "message-center/target/message-center-0.1.0.jar" -PassThru -NoNewWindow
Write-Host "[*] Message Center started (PID: $($messageCenter.Id), Port: 8082)"

Start-Sleep -Seconds 5

# Start frontend
Push-Location frontend
npm install | Out-Null
$frontend = Start-Process -FilePath "cmd.exe" -ArgumentList "/c", "npm run dev" -PassThru -NoNewWindow
Pop-Location
Write-Host "[*] Frontend started (PID: $($frontend.Id), Port: 5173)"

Write-Host ""
Write-Host "===================================================="
Write-Host "  [CN] Services Running"
Write-Host "===================================================="
Write-Host "  Web Dashboard: http://localhost:5173"
Write-Host "  Backend API:   http://localhost:8080"
Write-Host "  Data Service:  http://localhost:8081"
Write-Host "  Message Ctr:   http://localhost:8082"
Write-Host ""
Write-Host "  Health Check: http://localhost:8080/api/health"
Write-Host ""
Write-Host "  Service PIDs:"
Write-Host "    Backend:   $($backend.Id)"
Write-Host "    Data:      $($dataService.Id)"
Write-Host "    Message:   $($messageCenter.Id)"
Write-Host "    Frontend:  $($frontend.Id)"
Write-Host ""
Write-Host "  Close this window to stop all services"
Write-Host "===================================================="
Write-Host ""

Read-Host "Press Enter to continue"

# Cleanup
Stop-Process -Id $backend.Id -Force -ErrorAction SilentlyContinue
Stop-Process -Id $dataService.Id -Force -ErrorAction SilentlyContinue
Stop-Process -Id $messageCenter.Id -Force -ErrorAction SilentlyContinue
Stop-Process -Id $frontend.Id -Force -ErrorAction SilentlyContinue

Write-Host "All services stopped."
