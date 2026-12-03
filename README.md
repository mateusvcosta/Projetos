# TunaEngine · Sistemas de Computação em Cloud

Base da entrega: pasta CSharp do projeto Projetos. O cliente MAUI usa o Gateway YARP, que encaminha pedidos para Members, Events, Documents e Inventory. Os nomes de imagem do chart incluem gateway, members, events, documents, inventory e orchestrator.

## Executar em Minikube

A partir da raiz deste repositório, com Docker Desktop em execução, Minikube, kubectl e Helm 3 instalados:

```powershell
cd CSharp
minikube start --driver=docker
.\scripts\build-minikube.ps1
helm install scc ./chart --kube-context minikube -n scc-demo --create-namespace --wait --timeout 8m
kubectl --context minikube -n scc-demo get pods,svc,pvc,quota
kubectl --context minikube -n scc-demo port-forward svc/scc-gateway 8080:8080
```

O cliente usa o Gateway em `http://localhost:8080/`. Num dispositivo físico ou emulador, configurar `TUNAENGINE_GATEWAY_URL` para um endereço alcançável. Para atualizar uma instalação depois de alterar código, usar uma nova tag de imagem e atualizar `image.tag`, ou recriar os pods de desenvolvimento depois de carregar a imagem. Em CI a tag é o SHA do commit.

O namespace deve ser dedicado a esta instalação porque a quota de CPU se aplica a todos os seus pods. A base usa o provisionador de volumes do Minikube. O Secret de credenciais e o PVC são conservados após desinstalação. Para reutilizar os dados, manter ambos e reinstalar com o mesmo nome de release e namespace. As contas por serviço são criadas durante a inicialização de um volume vazio. Alterações posteriores aos nomes de bases de dados ou credenciais requerem migração explícita na base existente.

## Parametrização

Em `CSharp/chart/values.yaml`, configurar `apis.<nome>.port`, `apis.<nome>.replicas`, `apis.<nome>.resources` e `apis.<nome>.env` para uma API. Os serviços herdam os valores de `replicas`, `resources` e `env` da raiz. A propriedade `containerPort` configura a porta de escuta das APIs. As secções `mongo` e `orchestrator` definem as imagens ou respetivas opções de execução, portas e recursos. MongoDB usa uma réplica e um PVC. O Gateway comunica com as APIs pelos Services internos. A readiness dessas APIs executa um ping no MongoDB. O Gateway verifica se o processo está pronto e o teste integrado verifica as rotas.

## Orquestração em linguagem natural

O serviço aceita `POST /operations` com `text` e `apply` (por omissão, false). O classificador local usa frequências de palavras e similaridade de cosseno sobre exemplos rotulados de escala e quota. Uma política independente exige um alvo permitido e um valor absoluto dentro dos limites. Para experimentar um LLM local, indicar `orchestrator.modelEndpoint` com a URL completa compatível com Chat Completions, acessível do pod, e `orchestrator.modelName`. Se necessário, `modelKeySecret` referencia um Secret com a chave `apiKey`. O LLM devolve apenas uma classe. O cliente oficial Python constrói e envia alterações tipadas aos recursos permitidos pelo Role.

Com um segundo terminal a executar `kubectl --context minikube -n scc-demo port-forward svc/scc-orchestrator 8090:8090`, experimentar no PowerShell:

```powershell
$encoded = kubectl --context minikube -n scc-demo get secret scc-credentials -o jsonpath='{.data.operator}'
$headers = @{ Authorization = 'Bearer ' + [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($encoded)) }
$body = @{ text = 'Escala documents para 2 replicas'; apply = $false } | ConvertTo-Json
Invoke-RestMethod http://localhost:8090/operations -Method Post -Headers $headers -ContentType application/json -Body $body
```

Alterar `apply` para true para aplicar. Com os valores predefinidos, 5 réplicas são recusadas com HTTP 422. A conta do orquestrador só pode alterar a escala dos cinco Deployments e a quota designada no namespace.

## Testes e evidências

A partir de `CSharp`:

```powershell
dotnet test tests/Domain.Tests
python -m unittest discover -s orchestrator -v
helm lint --strict chart
python scripts/smoke.py --namespace scc-demo --replace-mongo
```

O último comando opera na release de demonstração. Cria um artigo pelo Gateway, regista o ID, substitui apenas o pod MongoDB, verifica o volume e volta a ler o mesmo artigo. Testa as rotas, a credencial de operador, uma recusa, a pré-visualização e a aplicação de escala e quota. Restaura a escala e a quota no fim. O teste funcional comunicado anteriormente para Auth e Inventory pertence a outra versão do projeto.

## GitHub Actions

O workflow fica na raiz do repositório, em `.github/workflows/scc.yml`, ao lado da pasta `CSharp`. Em push e pull request corre testes C# e Python e valida Helm. Num runner Ubuntu cria um Minikube efémero, constrói seis imagens, instala a aplicação e executa o teste integrado. Depois de passar, um push para o ramo principal ou para uma tag publica as mesmas imagens em `ghcr.io/<owner>/<repo>-<serviço>:<sha>`. A publicação requer permissão de escrita em Packages. Uma execução produz os artefactos `domain-test-results` e `cluster-evidence`. Para a entrega final, registar o URL da execução, o SHA e o resultado observado no relatório.

O relatório acompanha o repositório na pasta `docs`.
