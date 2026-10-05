param([switch]$Preflight)
$ErrorActionPreference='Stop'
if(-not $Preflight){throw 'Deploy blocked: cloud API, authentication and publication approval are not ready. Use -Preflight for read-only checks.'}
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$checks=@{schema_present=(Test-Path (Join-Path $bakaiRoot 'cloud\schema.sql'));env_template_present=(Test-Path (Join-Path $bakaiRoot 'cloud\.env.example'));github_cli_present=(Test-Path 'C:\BAKAI\tools\GitHubCLI\bin\gh.exe');cloud_api_candidate_present=(Test-Path (Join-Path $bakaiRoot 'cloud\src\index.js'));provider_integration_validated=$false;publication_approved=$false}
$checks | ConvertTo-Json
