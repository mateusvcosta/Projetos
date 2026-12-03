# Validação local em Minikube

Em 3 de dezembro de 2026, às 19:08:28, o Helm instalou a release `scc` no namespace `scc-demo`, revisão 1, com o estado `deployed`. Fonte: saída de PowerShell recolhida pelo grupo.

Na consulta `kubectl --context minikube -n scc-demo get pods,pvc`, os sete pods de Documents, Events, Gateway, Inventory, Members, MongoDB e Orchestrator estavam em `Running`, todos com `1/1` em READY e zero reinícios.

O PVC `data-scc-mongo-0` estava em `Bound` ao volume `pvc-51f4e810-88ef-4a16-9618-c344a12d0113`, com capacidade de 1 GiB, modo RWO e classe `standard`.

### Teste de integração no cluster

Comando executado pelo grupo em `CSharp` e saída observada:

```text
python .\scripts\smoke.py --namespace scc-demo --replace-mongo
OK • Gateway e seis rotas dos quatro serviços
OK • criação e leitura 6b11bf025e652a693297ae1e
OK • mesmo artigo e volume após substituição do pod MongoDB
OK • autenticação, recusa, pré-visualização, escala e quota observadas no Kubernetes
```

O teste recuperou o artigo original pelo ID depois de o StatefulSet substituir o pod MongoDB. O pod passou a ter outro UID e o PVC continuou associado ao mesmo volume. A API de operações recusou o pedido sem credencial (401) e a escala fora da política (422). A pré-visualização preservou o número de réplicas. O teste observou a escala aplicada e a alteração da quota no Kubernetes, e repôs os valores iniciais.

Falta registar o URL e o SHA de uma execução do GitHub Actions, os resultados xUnit e as referências das seis imagens publicadas no GHCR.
