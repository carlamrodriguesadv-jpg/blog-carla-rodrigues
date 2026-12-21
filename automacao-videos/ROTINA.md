# Rotina automática de vídeos · passo a passo para o Claude

Esta rotina roda **2 vezes por semana** (segunda e quarta, de manhã), por uma tarefa agendada no Claude.
Cada execução cria **1 vídeo com avatar** e o deixa no Metricool **aguardando a aprovação da Carla**.
Nada é publicado sem a aprovação dela.

Antes de começar, leia `PADRAO-AVATAR.md` e `VISUAIS.md` nesta pasta. O programa `gerar_video.py` já aplica
o padrão aprovado (Avatar 6, instrução de naturalidade e de boca, legenda, voz única e revezamento de visuais).

## 1. Conferir o saldo

`python3 automacao-videos/gerar_video.py saldo`

Se o saldo for **menor que US$ 4**, não gere nada: avise a Carla que é preciso colocar crédito na API da HeyGen
(app.heygen.com → API → adicionar saldo) e encerre.

## 2. Escolher o tema

`python3 automacao-videos/gerar_video.py proximo-tema`

- Se vier um artigo do blog, o vídeo é sobre ele.
- Se vier `erro` (todos os artigos já viraram vídeo), escolha você um tema de **direito criminal** de interesse
  geral (direitos de quem é investigado ou preso, audiência de custódia, habeas corpus, prisão preventiva,
  restituição de bens apreendidos, etc.) que **não esteja** no `historico` de `estado.json`. Use como `slug`
  um identificador curto do tema, por exemplo `tema-audiencia-de-custodia`.

## 3. Escrever o roteiro

Grave o roteiro num arquivo de texto (no diretório de rascunho da sessão, não no repositório). Regras:

- **25 a 35 segundos** de fala: de 60 a 85 palavras.
- Português do Brasil, linguagem simples, primeira pessoa (é a Carla falando).
- Começar com uma pergunta ou frase que prenda a atenção.
- Conteúdo **informativo**: sem promessa de resultado, sem chamar para contratar, sem citar casos de clientes,
  sem valores de honorários (regras de publicidade da advocacia, OAB).
- Não afirme nada de que não tenha segurança. Na dúvida, fale do princípio geral, e não de um detalhe.
- Terminar **exatamente** com: `Este conteúdo é apenas informativo. Eu sou Carla Rodrigues, advogada criminalista.`

## 4. Gerar o vídeo

`python3 automacao-videos/gerar_video.py gerar --slug "<slug>" --titulo "<título>" --roteiro <arquivo>`

Leva de 5 a 15 minutos. O resultado traz `video_url` (link do MP4 legendado na HeyGen), o visual usado e o custo.

## 5. Mandar para o Metricool, aguardando aprovação

1. `getBrandSettings`: a marca é `7168496` e o fuso é `America/Fortaleza`.
   Envie para as **4 redes escolhidas pela Carla** (todas conectadas em 21/12/2026), num único post:
   - Instagram: `instagramData` com `type: "REEL"` e `isAiGenerated: false`
   - TikTok: `tiktokData` com `isAigc: false` e `title` igual ao título do vídeo
   - Facebook: `facebookData` com `type: "REEL"`
   - LinkedIn: `linkedinData` com `type: "post"`
   Se o Metricool recusar alguma rede, envie para as outras e avise a Carla qual falhou, para ela conferir a conexão
   em https://app.metricool.com/brands/connections?blogId=7168496
2. Legenda do post: 2 ou 3 frases que resumam o vídeo, o aviso "Conteúdo informativo." e de 3 a 5 hashtags
   (#direitocriminal #advocaciacriminal #direitopenal, mais uma ou duas do tema).
3. Data de publicação: **o dia seguinte, às 12:00** (horário de Fortaleza).
4. **Não** marque o vídeo como feito com IA (decisão da Carla em 21/12/2026): `isAiGenerated` e `isAigc` sempre `false`.
5. Envie com `createScheduledPostForReview`, com revisora a própria Carla (o e-mail da conta) e `approvalSystem: "any"`.
   Se o plano do Metricool não permitir revisão, crie com `createScheduledPost` e `"draft": true` (rascunho:
   ela aprova publicando pelo Metricool). Nunca publique direto, sem rascunho ou revisão.

## 6. Registrar

Faça commit de `automacao-videos/estado.json` na branch `claude/peaceful-cray-mfujnx` e dê push.

## 7. Avisar a Carla

Mensagem curta: tema, visual usado, custo, saldo restante e o link do post no Metricool (`plannerUrl`),
com o roteiro completo para ela conferir antes de aprovar.

Se algo falhar, diga em uma frase o que falhou e o que ela precisa fazer, sem jargão.
