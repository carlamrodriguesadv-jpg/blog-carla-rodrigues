# Monitoramento semanal dos vídeos · passo a passo para o Claude

Roda **toda sexta de manhã**, por uma tarefa agendada no Claude.
Objetivo: perceber cedo se as redes estão **colocando o selo de IA** nos vídeos com avatar ou **reduzindo o alcance**
deles, já que a Carla decidiu (21/12/2026) não marcar os vídeos como feitos com IA.

Limitação: o Metricool **não informa** se a rede aplicou o selo de IA. O selo a Carla confere pelos links;
o alcance o Claude mede.

## 1. Juntar os vídeos

- Leia o `historico` de `automacao-videos/estado.json` (git pull antes): são os vídeos gerados pela automação.
- Se ainda não há nenhum vídeo publicado há pelo menos 2 dias, avise em uma frase que ainda não há o que medir e encerre.

## 2. Buscar os números no Metricool

`getAnalyticsDataByMetrics`, marca `7168496`, dos últimos 60 dias até hoje:

- Instagram Reels: `IGRE02` (data), `IGRE03` (texto), `IGRE06` (link), `IGRE11` (alcance), `IGRE23` (visualizações),
  `IGRE27` (retenção), `IGRE30` (taxa de pulo)
- TikTok: `TKPO02` (data), `TKPO05` (descrição), `TKPO03` (link), `TKPO07` (visualizações), `TKPO11` (alcance),
  `TKPO16` (% vindo do Para Você)
- Facebook Reels e LinkedIn: use `getAnalyticsAvailableMetrics` para achar os campos de data, link, alcance e
  visualizações, e busque do mesmo jeito.

Identifique os vídeos da automação pela data de publicação e pela legenda (comparando com o `historico`).

## 3. Analisar

Para cada rede, compare **os vídeos da última semana** com a **média dos vídeos anteriores** da mesma rede
(da automação e, se houver, os outros vídeos da Carla).

Sinal de alerta (qualquer um):
- alcance ou visualizações **50% abaixo** da média por 2 vídeos seguidos;
- no TikTok, a parte que vem do **Para Você** caindo para menos da metade da média;
- um vídeo da automação que **não aparece** nos dados da rede 2 dias depois da data marcada (pode ter sido recusado
  ou removido).

Com menos de 4 vídeos na rede, não há média confiável: apenas registre os números e diga que a comparação começa
quando houver mais vídeos.

## 4. Registrar

Acrescente ao fim de `automacao-videos/monitoramento.md` (crie se não existir) uma seção com a data e uma tabela
por rede (vídeo, data, alcance, visualizações, e a observação). Commit e push na branch `claude/peaceful-cray-mfujnx`.

## 5. Avisar a Carla

Mensagem curta, em português simples:

- **Tudo normal** ou **atenção** (e por quê, em uma frase).
- Os links dos vídeos da semana, pedindo que ela abra cada um e confira se aparece
  "Informações de IA" / "Rótulo de IA" (Instagram e Facebook) ou "Gerado por IA" (TikTok).
- Se houver alerta: proponha voltar a marcar como IA (é só mudar `isAiGenerated`/`isAigc` para `true` em `ROTINA.md`)
  e pergunte se ela quer. **Não mude sozinho.**
