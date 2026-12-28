param(
    [string]$AgentsSkillsDir = (Join-Path $env:USERPROFILE ".agents\skills"),
    [string]$ClaudeSkillsDir = (Join-Path $env:USERPROFILE ".claude\skills")
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Skills = @("easyeda-cli", "lceda-sch-rules", "hw-review", "lceda-layout-skill")

New-Item -ItemType Directory -Path $AgentsSkillsDir -Force | Out-Null
New-Item -ItemType Directory -Path $ClaudeSkillsDir -Force | Out-Null

foreach ($name in $Skills) {
    $src = Join-Path $RepoRoot "skills\$name"
    $dst = Join-Path $AgentsSkillsDir $name
    $link = Join-Path $ClaudeSkillsDir $name

    if (-not (Test-Path $src)) {
        throw "Missing skill source directory: $src"
    }

    if (Test-Path $dst) {
        Remove-Item -Recurse -Force $dst
    }
    robocopy $src $dst /E /XD __pycache__ .git .pytest_cache /XF *.pyc *.pyo .DS_Store /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -gt 7) {
        throw "robocopy failed for $name (exit=$LASTEXITCODE)"
    }

    if (Test-Path $link) {
        $item = Get-Item $link -Force
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            [IO.Directory]::Delete($link, $false)
        } else {
            Remove-Item -Recurse -Force $link
        }
    }
    New-Item -ItemType Junction -Path $link -Target $dst | Out-Null
    Write-Host "[OK] Installed $name -> $dst (linked at $link)"
}

Write-Host "`nAll 4 LCEDA skills installed successfully."
