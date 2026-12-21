#!/usr/bin/env python3
"""Automação de vídeos com avatar da Dra. Carla Rodrigues (HeyGen API v3).

Uso (da raiz do repositório):
  python3 automacao-videos/gerar_video.py proximo-tema
      Mostra o artigo mais recente do blog que ainda não virou vídeo.
  python3 automacao-videos/gerar_video.py gerar --slug SLUG --titulo "..." --roteiro roteiro.txt
      Gera o vídeo com o próximo visual do revezamento, espera ficar pronto,
      baixa o MP4 legendado e registra no histórico. Imprime um JSON com o resultado.
  python3 automacao-videos/gerar_video.py saldo
      Mostra o saldo da API da HeyGen.

A chave da API não fica aqui: o proxy da sessão a injeta nas chamadas para api.heygen.com.
Fora desse ambiente, defina HEYGEN_API_KEY.
"""
import argparse
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent
ARTIGOS = RAIZ / "client/src/data/articles.ts"
ESTADO = PASTA / "estado.json"
SAIDA = PASTA / "saida"

API = "https://api.heygen.com"
VOZ = "166ffd749cba4c1082a8294f61a11679"
REVEZAMENTO = [  # mesma ordem de VISUAIS.md
    ("Carla06", "6b52d71f81cf477383500823b40e5a1d"),
    ("Foto01", "2246a2b74fd3434196e18a44783b8913"),
    ("Carla05", "06919c419f704d8b9578dfd3ec2fde82"),
    ("Carla03", "a7a3de55d6614c3bb4c9d439bb71aded"),
    ("Carla01", "112a922e06884203af73b1a362f2c2af"),
]
MOTION_PROMPT = (
    "Speak naturally and calmly, like a professional lawyer talking to the camera. "
    "Keep lip movements clearly and precisely synchronized with every word of the speech. "
    "Use small, natural head movements and subtle, open-handed gestures. "
    "Keep a serene, confident facial expression with natural blinking. "
    "No exaggerated or repetitive movements."
)
ENCERRAMENTO = "Este conteúdo é apenas informativo. Eu sou Carla Rodrigues, advogada criminalista."


def _ctx():
    ca = "/root/.ccr/ca-bundle.crt"
    return ssl.create_default_context(cafile=ca) if os.path.exists(ca) else ssl.create_default_context()


def api(metodo, caminho, corpo=None):
    dados = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(API + caminho, data=dados, method=metodo, headers={
        "X-Api-Key": os.environ.get("HEYGEN_API_KEY", "proxy-injected"),
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, context=_ctx(), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Erro da HeyGen ({e.code}) em {caminho}: {e.read().decode()[:500]}")


def ler_estado():
    if ESTADO.exists():
        return json.loads(ESTADO.read_text())
    return {"proximo_visual": 0, "historico": []}


def salvar_estado(estado):
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n")


def artigos():
    texto = ARTIGOS.read_text()
    blocos = re.findall(r'title:\s*"((?:[^"\\]|\\.)*)",\s*slug:\s*"([^"]+)"(.*?)publishedAt:\s*"([^"]+)"', texto, re.S)
    lista = [{"titulo": t, "slug": s, "data": d} for t, s, _, d in blocos]
    return sorted(lista, key=lambda a: a["data"], reverse=True)


def cmd_proximo_tema(_):
    feitos = {h["slug"] for h in ler_estado()["historico"]}
    for a in artigos():
        if a["slug"] not in feitos:
            print(json.dumps(a, ensure_ascii=False))
            return
    print(json.dumps({"erro": "todos os artigos do blog já viraram vídeo"}, ensure_ascii=False))


def cmd_saldo(_):
    carteira = api("GET", "/v3/users/me")["data"]["wallet"]
    print(json.dumps({"saldo_usd": carteira["remaining_balance"]}))


def cmd_gerar(args):
    roteiro = Path(args.roteiro).read_text().strip()
    if ENCERRAMENTO not in roteiro:
        sys.exit("O roteiro precisa terminar com o encerramento padrão: " + ENCERRAMENTO)
    estado = ler_estado()
    i = estado["proximo_visual"] % len(REVEZAMENTO)
    nome, avatar = REVEZAMENTO[i]
    corpo = {
        "type": "avatar",
        "avatar_id": avatar,
        "voice_id": VOZ,
        "title": args.titulo[:100],
        "script": roteiro,
        "engine": {"type": "heygen-avatar-6", "motion_expressiveness": "less"},
        "motion_prompt": MOTION_PROMPT,
        "resolution": "1080p",
        "aspect_ratio": "9:16",
        "caption": {"file_format": "srt", "style": "default"},
    }
    saldo_antes = api("GET", "/v3/users/me")["data"]["wallet"]["remaining_balance"]
    video_id = api("POST", "/v3/videos", corpo)["data"]["video_id"]
    print(f"Gerando com o visual {nome} (video_id {video_id})...", file=sys.stderr)
    for _ in range(90):  # até 30 minutos
        d = api("GET", f"/v3/videos/{video_id}")["data"]
        if d["status"] in ("completed", "failed"):
            break
        time.sleep(20)
    if d["status"] != "completed":
        sys.exit(f"O vídeo não ficou pronto: {d['status']} {d.get('failure_message')}")
    url = d.get("captioned_video_url") or d["video_url"]
    SAIDA.mkdir(exist_ok=True)
    arquivo = SAIDA / f"{datetime.now():%Y-%m-%d}-{args.slug[:40]}.mp4"
    _baixar(url, arquivo)
    saldo_depois = api("GET", "/v3/users/me")["data"]["wallet"]["remaining_balance"]
    registro = {
        "data": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "slug": args.slug,
        "titulo": args.titulo,
        "visual": nome,
        "video_id": video_id,
        "duracao_s": round(d.get("duration") or 0, 1),
        "custo_usd": round(saldo_antes - saldo_depois, 2),
        "roteiro": roteiro,
    }
    estado["historico"].append(registro)
    estado["proximo_visual"] = i + 1
    salvar_estado(estado)
    print(json.dumps({**registro, "video_url": url, "arquivo": str(arquivo), "saldo_usd": saldo_depois},
                     ensure_ascii=False))


def _baixar(url, destino):
    with urllib.request.urlopen(url, context=_ctx(), timeout=300) as r, open(destino, "wb") as f:
        while bloco := r.read(1 << 20):
            f.write(bloco)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("proximo-tema").set_defaults(f=cmd_proximo_tema)
    sub.add_parser("saldo").set_defaults(f=cmd_saldo)
    g = sub.add_parser("gerar")
    g.add_argument("--slug", required=True)
    g.add_argument("--titulo", required=True)
    g.add_argument("--roteiro", required=True)
    g.set_defaults(f=cmd_gerar)
    args = p.parse_args()
    args.f(args)


if __name__ == "__main__":
    main()
