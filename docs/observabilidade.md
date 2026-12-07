# Observabilidade

## Subir a stack

Defina as credenciais do Grafana no PowerShell (a senha fica apenas na variável de ambiente desta sessão):

```powershell
$env:GF_SECURITY_ADMIN_USER = Read-Host "Usuário admin do Grafana"
$grafanaPassword = Read-Host "Senha admin do Grafana" -AsSecureString
$env:GF_SECURITY_ADMIN_PASSWORD = [System.Net.NetworkCredential]::new("", $grafanaPassword).Password
Remove-Variable grafanaPassword
docker compose up -d --build
```

O Compose continua usando as variáveis do `.env` local para o PostgreSQL. As chaves do Grafana também estão em `.env.example`; mantenha os valores reais fora do repositório.

URLs:

- API e documentação OpenAPI: <http://localhost:8000/docs>
- Métricas da API: <http://localhost:8000/metrics>
- Prometheus: <http://localhost:9090>
- Grafana: <http://localhost:3000>

O dashboard **Controle Financeiro - Observabilidade** é provisionado automaticamente no Grafana. O datasource Prometheus também é provisionado. A seleção inicial mostra os últimos 15 minutos e atualiza a cada 5 segundos.

## Painéis

- **Latência p50 e p95:** quantis do histograma `http_request_duration_seconds` em janela de 5 minutos.
- **Respostas 5xx e 4xx:** percentual de cada classe sobre o total, em janela de 5 minutos.
- **Requisições por segundo por rota:** taxa agrupada pela rota FastAPI.
- **CPU e memória residente:** recursos do processo da API (`process_cpu_seconds_total` e `process_resident_memory_bytes`).

As requisições a `/metrics` e `/health` são excluídas das métricas de tráfego. O middleware de logs registra uma linha JSON por requisição com horário, nível, método, caminho, status e duração; não registra corpo nem query string.

## Gerar tráfego de demonstração

No PowerShell, faça chamadas válidas à listagem e chamadas a uma rota inexistente para gerar respostas 404:

```powershell
1..30 | ForEach-Object {
    Invoke-RestMethod -Uri "http://localhost:8000/movimentacoes/" -Method Get | Out-Null
    try {
        Invoke-RestMethod -Uri "http://localhost:8000/rota-inexistente" -Method Get | Out-Null
    } catch {
        # A resposta 404 é intencional para a demonstração.
    }
    Start-Sleep -Milliseconds 200
}
```

Para acompanhar os logs JSON da API:

```powershell
docker compose logs -f api
```
