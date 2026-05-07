# 每日简报自动运行脚本
# 由计划任务调用，输出日志到 log_daily.txt

$env:PYTHONIOENCODING = "UTF-8"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogFile = Join-Path $ScriptDir "log_daily.txt"
$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

"[$Timestamp] 开始运行每日简报..." | Out-File -Append $LogFile

# 默认模式：default（AI科技+市场需求+独立出海+赚钱机会）
# 可选：quick（仅AI雷达省钱）/ full（全部7个Agent）
$Mode = "default"

try {
    python "$ScriptDir\main.py" --mode $Mode 2>&1 | ForEach-Object {
        "$_" | Out-File -Append $LogFile
    }
    "  ✓ 运行完成" | Out-File -Append $LogFile
} catch {
    "  ✗ 运行失败: $_" | Out-File -Append $LogFile
}

# 生成并部署新闻站
try {
    "  [新闻站] 开始生成并部署..." | Out-File -Append $LogFile
    python "$ScriptDir\deploy_news.py" 2>&1 | ForEach-Object {
        "$_" | Out-File -Append $LogFile
    }
    "  [新闻站] ✓ 部署完成" | Out-File -Append $LogFile
} catch {
    "  [新闻站] ✗ 部署失败: $_" | Out-File -Append $LogFile
}

$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
"[$Timestamp] 运行结束" | Out-File -Append $LogFile
"---" | Out-File -Append $LogFile

# 可选：每周日运行周报
$DayOfWeek = (Get-Date).DayOfWeek
if ($DayOfWeek -eq "Sunday") {
    try {
        python "$ScriptDir\weekly_report.py" 2>&1 | Out-File -Append $LogFile
    } catch {
        "  周报生成失败: $_" | Out-File -Append $LogFile
    }
}
