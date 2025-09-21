# Starts port-forwards and runs a quick demo sequence against Agentic Concierge and MCP tools.
# Usage: run in PowerShell from repo root: .\demos\cli\demo.ps1

function Start-PortForward {
  param(
    [string]$Resource,
    [string]$LocalPort,
    [string]$RemotePort
  )
  Write-Host "Port-forward $Resource $($LocalPort):$($RemotePort)" -ForegroundColor Cyan
  Start-Job -ScriptBlock {
    param($res,$lp,$rp)
    kubectl port-forward $res "$lp`:$rp"
  } -ArgumentList $Resource,$LocalPort,$RemotePort | Out-Null
}

# Start port-forwards as background jobs
Start-PortForward -Resource "svc/agentic-concierge-service" -LocalPort 8088 -RemotePort 8080
Start-PortForward -Resource "svc/mcp-server-service" -LocalPort 8081 -RemotePort 8081
Start-PortForward -Resource "svc/frontend" -LocalPort 8080 -RemotePort 80

Start-Sleep -Seconds 3

# Test health
Write-Host "Health checks" -ForegroundColor Green
Invoke-RestMethod -Uri "http://127.0.0.1:8088/health" -Method GET | ConvertTo-Json -Depth 5
Invoke-RestMethod -Uri "http://127.0.0.1:8081/health" -Method GET | ConvertTo-Json -Depth 5

# Concierge text query
Write-Host "Concierge text query" -ForegroundColor Green
$body = @{ type = "text"; text = "Find vintage camera accessories under $50" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8088/concierge/query" -Method POST -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 6

# Session events (simulate confusion)
Write-Host "Session events (simulate confusion)" -ForegroundColor Green
$body = @{ events = @(@{ type = "pause"; ms = 8000 }); notes = "I'm not sure which lens to pick" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8088/events/session" -Method POST -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 6

# Trust / reviews
Write-Host "Trust reviews summary" -ForegroundColor Green
$body = @{ product_id = "OLJCESPC7Z" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8088/trust/reviews" -Method POST -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 6

# MCP tools: product catalog
Write-Host "MCP get_product_catalog" -ForegroundColor Green
Invoke-RestMethod -Uri "http://127.0.0.1:8081/tools/get_product_catalog?category_filter=vintage" -Method GET | ConvertTo-Json -Depth 6

Write-Host "Open Online Boutique UI at http://127.0.0.1:8080" -ForegroundColor Yellow

Write-Host "Note: Port-forward jobs are running in background. To stop them, run: Get-Job | Stop-Job" -ForegroundColor Yellow
