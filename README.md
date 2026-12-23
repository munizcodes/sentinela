# Sentinela

[![Testes](https://github.com/munizcodes/sentinela/actions/workflows/testes.yml/badge.svg)](https://github.com/munizcodes/sentinela/actions/workflows/testes.yml)

**Monitor de serviços HTTP em Python.** Quando um serviço volta a responder, o último código 200 esconde a falha anterior. O Sentinela mostra o estado atual ao lado do histórico para que a recuperação fique visível.

![Prévia do Sentinela com medições da demonstração local](previa.svg)

## Experimente uma falha sem desligar o sistema

No Windows com Docker Desktop e PowerShell, execute:

~~~powershell
git clone https://github.com/munizcodes/sentinela.git
cd sentinela
./iniciar.ps1
~~~

1. Abra o [painel local](http://127.0.0.1:5090/). A primeira medição leva cerca de 30 segundos.
2. Compare **Saúde da API** com **Catálogo de demonstração**. O catálogo responde 503 por 30 segundos a cada dois minutos. As requisições são reais e a falha é intencional.
3. Expanda **Ver medições**. Quando o catálogo voltar a 200, a falha ainda aparecerá no histórico. A atualização automática pausa enquanto a lista estiver aberta.
4. Veja os mesmos dados na [API do catálogo](http://127.0.0.1:5090/api/servicos/catalogo).

Para parar, use `docker compose stop`. Para retomar, use `docker compose start`. O script cria uma senha privada em `.env` na primeira execução. Preserve esse arquivo enquanto mantiver o volume do banco.

## Como os dados chegam à tela

~~~mermaid
flowchart LR
  B[Celery Beat] -->|a cada 30 s| R[(Redis)]
  R --> W[Worker Python]
  W -->|GET| S[Serviços HTTP]
  W -->|grava resultado| P[(PostgreSQL)]
  P --> F[Flask]
  F --> D[Painel HTML]
  F --> A[API JSON]
~~~

- **[Coleta](sonda.py)** · Uma tentativa por ciclo, sem seguir redirecionamentos. O relógio monotônico mede até a chegada dos cabeçalhos ou até o erro. Um timeout fica sem código HTTP.
- **[Armazenamento](banco.py)** · As consultas usam parâmetros e um índice por serviço e ordem de inserção. A cada gravação são removidas as amostras com mais de sete dias.
- **[Indicadores](app.py)** · O painel usa até 30 amostras por serviço. Sucesso é a fração de respostas 200–399. A mediana considera a duração de todas as tentativas. Depois de 90 segundos sem coleta, o estado muda para dados atrasados.

## API de leitura

| Rota GET | Resultado |
|---|---|
| `/saude` | Confirma que o processo Flask responde |
| `/api/servicos` | Todos os serviços e seus indicadores |
| `/api/servicos/catalogo` | Amostras da mais recente para a mais antiga, com horário UTC |
| `/api/servicos/inexistente` | Erro 404 em JSON |

## Testes

~~~powershell
docker compose exec web python -m unittest -v
~~~

Os [oito testes](test_sentinela.py) simulam as respostas HTTP, falhas de conexão, atraso de coleta e recuperação. O [GitHub Actions](.github/workflows/testes.yml) executa a suíte em cada push e pull request.

## Escopo e decisões

O painel é local, sem login, publicado apenas em 127.0.0.1. Os destinos ficam em [servicos.py](servicos.py). Para medir outro serviço autorizado, edite o arquivo e rode o script novamente. As métricas antigas ficam associadas à chave do serviço, então escolha uma chave nova se mudar o destino.

O agendador e o worker compartilham um contêiner para simplificar a demonstração. Use uma única réplica. A demonstração roda no mesmo computador dos serviços monitorados e não detecta a queda da própria máquina. A porcentagem de sucesso mede amostras, não tempo de disponibilidade contratual.

## Créditos

Projeto de estudo de [Gabriel Muniz Dorotea](https://github.com/munizcodes), inspirado no [WatchDog de indiser](https://github.com/indiser/WatchDog). Implementação independente com foco no estudo de monitoramento assíncrono.
