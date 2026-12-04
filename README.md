## Microservice Health & Uptime Monitor

Microservice Health & Uptime Monitor is a lightweight FastAPI service that probes target URLs, records response status and latency, and exposes Prometheus metrics. Whenever you push code changes, GitHub Actions builds and pushes a fresh container image to a registry, which you deploy onto a Killercoda Kubernetes cluster. Prometheus scrapes the service metrics and visualizes uptime and response times in Grafana.
