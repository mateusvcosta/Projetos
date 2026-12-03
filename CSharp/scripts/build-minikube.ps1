param([string]$Profile = 'minikube')
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$images = [ordered]@{
    gateway = 'TunaEngine.Gateway'
    documents = 'TunaEngine.DocumentsService'
    events = 'TunaEngine.EventsService'
    inventory = 'TunaEngine.InventoryService'
    members = 'TunaEngine.MembersService'
    orchestrator = 'orchestrator'
}
foreach ($name in $images.Keys) {
    minikube -p $Profile image build -t "tunaengine-${name}:local" (Join-Path $root $images[$name])
    if ($LASTEXITCODE -ne 0) { throw "Falhou a construção da imagem de $name." }
}
