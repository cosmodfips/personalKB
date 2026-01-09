# 查找并终止 uvicorn 进程
$port = 8000
$tcp = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue

if ($tcp) {
    $processId = $tcp.OwningProcess
    Write-Host "Found process on port $port with PID: $processId"
    Stop-Process -Id $processId -Force
    Write-Host "Process terminated."
} else {
    Write-Host "No process found on port $port."
}
