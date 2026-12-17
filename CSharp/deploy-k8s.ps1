param(
    [string]$Profile = 'minikube',
    [string]$Namespace = 'scc-demo',
    [string]$Release = 'scc',
    [string]$ImageTag = ''
)
$ErrorActionPreference = 'Stop'
if ([string]::IsNullOrWhiteSpace($ImageTag)) {
    $ImageTag = 'local-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
}
if ($ImageTag -notmatch '^[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}$') {
    throw "Tag de imagem inválida: $ImageTag."
}
if ($env:OS -eq 'Windows_NT' -and !(Get-Command helm -ErrorAction SilentlyContinue)) {
    # WinGet may have updated the persisted PATH after this terminal started.
    $paths = @(
        [Environment]::GetEnvironmentVariable('Path', 'User')
        [Environment]::GetEnvironmentVariable('Path', 'Machine')
        (Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Links')
        (Join-Path $env:ProgramFiles 'WinGet\Links')
    )
    foreach ($directory in ($paths -split ';' | Where-Object { $_ })) {
        $directory = [Environment]::ExpandEnvironmentVariables($directory.Trim().Trim('"'))
        if (Test-Path -LiteralPath (Join-Path $directory 'helm.exe') -PathType Leaf) {
            $env:Path += ";$directory"
            break
        }
    }
}
foreach ($command in 'minikube','helm','kubectl') {
    if (!(Get-Command $command -ErrorAction SilentlyContinue)) { throw "Comando em falta no PATH: $command." }
}
& (Join-Path $PSScriptRoot 'scripts/build-minikube.ps1') -Profile $Profile -ImageTag $ImageTag
if ($LASTEXITCODE -ne 0) { throw 'A construção das imagens falhou.' }
$imageTagOverride = "image.tag=$ImageTag"
helm upgrade --install $Release (Join-Path $PSScriptRoot chart) --kube-context $Profile --namespace $Namespace --create-namespace --wait --timeout 8m --set-string $imageTagOverride
if ($LASTEXITCODE -ne 0) { throw 'O Helm falhou ao instalar ou atualizar a release.' }
