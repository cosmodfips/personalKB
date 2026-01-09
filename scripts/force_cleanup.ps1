Write-Host "🛑 Killing all Python processes..."
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

$DB_PATH = "data\kb.sqlite"
$VECTOR_DB_PATH = "data\chroma_db"

if (Test-Path $DB_PATH) {
    Remove-Item $DB_PATH -Force
    Write-Host "✅ Deleted SQLite DB"
}

if (Test-Path $VECTOR_DB_PATH) {
    Remove-Item $VECTOR_DB_PATH -Recurse -Force
    Write-Host "✅ Deleted Vector DB"
}

Write-Host "🔄 Re-initializing Database..."
.venv\Scripts\python scripts/init_db.py
