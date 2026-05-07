# 安装依赖并创建 Windows 计划任务
# 以管理员身份运行此脚本

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "=== 前沿消息简报 - 自动安装脚本 ===" -ForegroundColor Cyan

# 1. 安装依赖
Write-Host "[1/3] 安装 Python 依赖..." -ForegroundColor Yellow
pip install -r "$ScriptDir\requirements.txt" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "  ✗ 安装失败" -ForegroundColor Red
    exit 1
}
Write-Host "  ✓ 依赖安装完成" -ForegroundColor Green

# 2. 创建日志目录
$null = New-Item -ItemType Directory -Path "$ScriptDir\archive" -Force

# 3. 创建计划任务
$TaskName = "DailyFrontierBriefing"
$RunScriptPath = "$ScriptDir\run_daily.ps1"
$LogPath = "$ScriptDir\log_daily.txt"

# 先清理旧任务
$null = schtasks /delete /tn $TaskName /f 2>$null

# 创建任务：每天早上 7:00 运行
$ArgLine = '-NoProfile -ExecutionPolicy Bypass -File "' + $RunScriptPath + '"'
$Action = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument $ArgLine
$Trigger = New-ScheduledTaskTrigger -Daily -At "07:00"
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 2)
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal -Force

if ($?) {
    Write-Host "  ✓ 计划任务已创建" -ForegroundColor Green
    Write-Host "  任务名称: " $TaskName -ForegroundColor Green
    Write-Host "  触发时间: 每天 07:00" -ForegroundColor Green
    Write-Host "  运行模式: full（5个Agent并行）" -ForegroundColor Green
    Write-Host "  日志文件: " $LogPath -ForegroundColor Green
    Write-Host ""
    Write-Host "  明天 07:00 将自动运行第一次简报并推送到微信群"
} else {
    Write-Host "  ✗ 创建失败，请以管理员身份运行" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== 安装完成 ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "可用命令:" -ForegroundColor Yellow
Write-Host "  python main.py              # 默认模式"
Write-Host "  python main.py --mode full  # 全部5个Agent"
Write-Host "  python main.py --mode quick # 仅AI雷达(省钱)"
pause
