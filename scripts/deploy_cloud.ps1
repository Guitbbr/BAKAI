param([switch]$Preflight,[switch]$DryRun)
$ErrorActionPreference='Stop'
if(-not($Preflight -or $DryRun)){throw 'Live deployment requires provider authentication and configuration. Use -Preflight or -DryRun; no publication occurs with these options.'}
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$approvalPath=Join-Path $bakaiRoot 'data\cloud-publication-approval.json'
$approved=$false
if(Test-Path -LiteralPath $approvalPath){$approved=(Get-Content -LiteralPath $approvalPath -Raw | ConvertFrom-Json).approved -eq $true}
$checks=@{schema_present=(Test-Path (Join-Path $bakaiRoot 'cloud\schema.sql'));lifecycle_migration_present=(Test-Path (Join-Path $bakaiRoot 'cloud\migrations\003_run_lifecycle.sql'));env_template_present=(Test-Path (Join-Path $bakaiRoot 'cloud\.env.example'));github_cli_present=(Test-Path 'C:\BAKAI\tools\GitHubCLI\bin\gh.exe');cloud_api_candidate_present=(Test-Path (Join-Path $bakaiRoot 'cloud\src\index.js'));provider_integration_validated=$false;publication_approved=$approved}
$checks | ConvertTo-Json
if($DryRun){
 $nodePathFile=Join-Path $bakaiRoot 'data\cloud-node-path.txt'
 if(-not(Test-Path -LiteralPath $nodePathFile)){throw 'Local deployment tooling path missing; see OPERATIONS_RUNBOOK.'}
 $nodeExe=Join-Path ((Get-Content -LiteralPath $nodePathFile -Raw).Trim()) 'node.exe'
 $wrangler=Join-Path $bakaiRoot 'cloud\node_modules\wrangler\bin\wrangler.js'
 if(-not((Test-Path -LiteralPath $nodeExe) -and (Test-Path -LiteralPath $wrangler))){throw 'Deployment tooling missing'}
 $env:WRANGLER_SEND_METRICS='false'
 Push-Location (Join-Path $bakaiRoot 'cloud')
 try{& $nodeExe $wrangler deploy --config wrangler.example.json --dry-run --outdir ..\data\cloud-dry-run;if($LASTEXITCODE -ne 0){throw 'Cloud packaging failed'}}finally{Pop-Location}
}
