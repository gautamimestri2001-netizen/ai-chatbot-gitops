# Runbook

## ChatbotDown
1. `kubectl get pods`
2. `kubectl describe pod <pod-name>` and `kubectl logs <pod-name>`
3. Bad release: revert the Git commit. Argo CD syncs the cluster back.

## ChatbotErrors
The app cannot reach the model.
1. `kubectl logs deployment/ollama`
2. `kubectl exec deployment/ollama -- ollama list` (is the model downloaded?)
