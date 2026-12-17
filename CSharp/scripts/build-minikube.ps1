param(
    [string]$Profile = 'minikube',
    [string]$ImageTag = 'local'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$images = [ordered]@{
    gateway = @{ context = 'TunaEngine.Gateway'; dockerfile = 'Dockerfile' }
    documents = @{ context = 'TunaEngine.DocumentsService'; dockerfile = 'Dockerfile' }
    events = @{ context = 'TunaEngine.EventsService'; dockerfile = 'Dockerfile' }
    inventory = @{ context = 'TunaEngine.InventoryService'; dockerfile = 'Dockerfile' }
    members = @{ context = 'TunaEngine.MembersService'; dockerfile = 'Dockerfile' }
    checklists = @{ context = 'TunaEngine.ChecklistsService'; dockerfile = 'dockerfile' }
    orchestrator = @{ context = 'orchestrator'; dockerfile = 'Dockerfile' }
}
if ($ImageTag -notmatch '^[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}$') {
    throw "Tag de imagem inválida: $ImageTag."
}
foreach ($name in $images.Keys) {
    $context = Join-Path $root $images[$name].context
    $tag = "tunaengine-${name}:$ImageTag"
    minikube -p $Profile image build -t $tag -f $images[$name].dockerfile $context
    if ($LASTEXITCODE -ne 0) {
        throw "Falhou a construção da imagem de $name."
    }

    $availableImages = & minikube -p $Profile image ls
    $imageListExitCode = $LASTEXITCODE
    $tagPattern = [regex]::Escape($tag) + '$'
    if ($imageListExitCode -ne 0 -or !($availableImages -match $tagPattern)) {
        throw "A imagem $tag não ficou disponível no Minikube."
    }
}
