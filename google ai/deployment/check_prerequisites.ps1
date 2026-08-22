$required = @("docker", "gcloud", "git")
$missing = @()

foreach ($command in $required) {
    if (Get-Command $command -ErrorAction SilentlyContinue) {
        Write-Host "OK      $command"
    } else {
        Write-Host "MISSING $command"
        $missing += $command
    }
}

if ($missing.Count -gt 0) {
    Write-Host "Install the missing tools, restart VS Code, and run this check again."
    exit 1
}

Write-Host "All deployment prerequisites are available."
