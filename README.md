# AI Chatbot with GitOps and Monitoring

A DevOps practice project: a small chatbot that uses a local AI model (Ollama, `smollm:135m`), deployed to Kubernetes by Argo CD and monitored with Prometheus and Grafana.

```
git push -> GitHub Actions -> tests -> Docker image -> kind cluster
                                                        |
                            Argo CD reads chart/ from Git and deploys:
                  chatbot -> Ollama      Prometheus -> Grafana
```

On every push the pipeline asks the chatbot a question and checks that Prometheus has the metrics and Grafana has the dashboard.

| Path | Purpose |
|---|---|
| `app.py`, `test_app.py` | Chatbot API and tests |
| `chart/` | Helm chart: chatbot, Ollama, Prometheus, Grafana |
| `argocd.yml` | Argo CD Application |
| `.github/workflows/ci.yml` | Pipeline |
| `RUNBOOK.md` | What to do when something breaks |

The cluster is temporary and exists only during a pipeline run. The model is very small, so its answers are often inaccurate.
