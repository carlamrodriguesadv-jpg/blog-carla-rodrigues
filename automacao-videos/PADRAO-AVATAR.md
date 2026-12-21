# Padrão dos vídeos com avatar · Dra. Carla Rodrigues

Este arquivo guarda as instruções que valem para **todo** vídeo com avatar gerado na HeyGen.
Quem gerar um vídeo (pessoa ou automação) segue este padrão sem precisar perguntar de novo.

## Instrução da Carla (sempre)

> Manter o meu avatar sempre de forma natural, acompanhando a fala com os movimentos da boca,
> e com legenda.

Na prática:

- **Naturalidade:** expressão serena e profissional, gestos pequenos e calmos, sem exagero.
- **Boca sincronizada com a fala:** os lábios acompanham cada palavra com clareza.
- **Legenda:** sempre ligada, gravada no próprio vídeo.

## Como isso vira configuração na API da HeyGen

| Campo | Valor | Por quê |
|---|---|---|
| `avatar_id` | revezamento entre os 5 visuais aprovados (lista em `VISUAIS.md`) | Para não ficar sempre o mesmo visual |
| `voice_id` | `166ffd749cba4c1082a8294f61a11679` (voz da Carla06) | A mesma voz em todos os visuais |
| `engine` | `{"type": "heygen-avatar-6", "motion_expressiveness": "less"}` | Motor mais novo, com melhor sincronia da boca e gestos contidos. O motor padrão (Avatar IV) **não aceita** a instrução de movimento: foi o que deixou a boca fraca no primeiro teste |
| `motion_prompt` | texto abaixo | A instrução de naturalidade e sincronia |
| `caption` | `{"file_format": "srt", "style": "default"}` | Legenda gravada no vídeo (usar o arquivo `captioned_video_url`) |
| `aspect_ratio` | `9:16` | Vertical, para Instagram e TikTok |
| `resolution` | `1080p` | Qualidade padrão |

Texto do `motion_prompt` (em inglês, que é como o motor entende melhor):

```text
Speak naturally and calmly, like a professional lawyer talking to the camera. Keep lip movements clearly and precisely synchronized with every word of the speech. Use small, natural head movements and subtle, open-handed gestures. Keep a serene, confident facial expression with natural blinking. No exaggerated or repetitive movements.
```

## Exemplo de pedido completo

```json
{
  "type": "avatar",
  "avatar_id": "6b52d71f81cf477383500823b40e5a1d",
  "voice_id": "166ffd749cba4c1082a8294f61a11679",
  "title": "<título do vídeo>",
  "script": "<roteiro aprovado>",
  "engine": { "type": "heygen-avatar-6", "motion_expressiveness": "less" },
  "motion_prompt": "Speak naturally and calmly, like a professional lawyer talking to the camera. Keep lip movements clearly and precisely synchronized with every word of the speech. Use small, natural head movements and subtle, open-handed gestures. Keep a serene, confident facial expression with natural blinking. No exaggerated or repetitive movements.",
  "resolution": "1080p",
  "aspect_ratio": "9:16",
  "caption": { "file_format": "srt", "style": "default" }
}
```

## Regras do roteiro

- Conteúdo **informativo**, sem promessa de resultado e sem chamada para contratar (publicidade da advocacia, OAB).
- Terminar com: "Este conteúdo é apenas informativo. Eu sou Carla Rodrigues, advogada criminalista."
- Cada roteiro passa pela aprovação da Carla antes de publicar.

## Histórico

- **21/12/2026:** primeiro teste (Carla06, 28 s) feito no motor padrão (Avatar IV), sem instrução de movimento. A Carla achou que a boca não ficou boa. A partir de agora vale o padrão acima.
- **21/12/2026:** segundo teste com o padrão acima (Avatar 6 + `motion_prompt` + legenda), mesmo roteiro. **Aprovado pela Carla.** Custo: US$ 2,70 por 28 s (cerca de US$ 5,80 por minuto).
