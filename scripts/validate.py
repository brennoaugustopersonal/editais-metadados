#!/usr/bin/env python3
"""Valida data/editais.json contra as regras do schema, só com a stdlib.

Uso: python3 scripts/validate.py [caminho-do-json]
Sem dependências. Não acessa a rede (link oficial é conferido por formato,
não por requisição — quem revisa o PR abre o link).
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ROOT / "data" / "editais.json"

STATUS = {
    "sem_edital", "aguardando_autorizacao", "autorizado", "edital_publicado",
    "inscricoes_abertas", "inscricoes_encerradas", "prova_realizada",
    "homologado", "suspenso", "cancelado",
}
ESFERAS = {"federal", "estadual", "municipal", "distrital", None}
REQUIRED = [
    "id", "orgao", "cargo", "banca", "edital_numero", "data_publicacao",
    "vagas_imediatas", "vagas_cadastro_reserva", "salario_brl",
    "taxa_inscricao_brl", "inscricoes", "data_prova", "link_oficial",
    "status", "fontes", "notas", "atualizado_em",
]
OPTIONAL = {"orgao_sigla", "esfera", "uf", "municipio", "escolaridade",
            "requisitos_resumo"}
# Este repositório é só de metadados: nada de banco de questões/prova republicada.
FORBIDDEN = {"questoes", "questão", "prova_pdf", "gabarito", "gabarito_texto",
             "texto_edital", "conteudo_programatico", "apostila"}
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
UF_RE = re.compile(r"^[A-Z]{2}$")


def _is_date(value):
    if not isinstance(value, str):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return len(value) == 10


def _is_url(value):
    if not isinstance(value, str):
        return False
    p = urlparse(value)
    return p.scheme in ("http", "https") and bool(p.netloc) and "." in p.netloc


def validate_entry(e, where="entry"):
    """Retorna lista de erros (vazia = válido)."""
    errs = []
    if not isinstance(e, dict):
        return [f"{where}: deve ser um objeto JSON"]
    for key in e:
        if key in FORBIDDEN:
            errs.append(f"{where}: campo proibido '{key}' (só metadados, sem questões/provas)")
        elif key not in REQUIRED and key not in OPTIONAL:
            errs.append(f"{where}: campo desconhecido '{key}'")
    for key in REQUIRED:
        if key not in e:
            errs.append(f"{where}: falta campo obrigatório '{key}'")
    if errs:
        return errs

    if not isinstance(e["id"], str) or not ID_RE.match(e["id"]):
        errs.append(f"{where}: id deve ser kebab-case [a-z0-9-]")
    if not isinstance(e["orgao"], str) or len(e["orgao"].strip()) < 2:
        errs.append(f"{where}: orgao deve ser texto não vazio")
    for key in ("cargo", "banca", "edital_numero", "escolaridade",
                "requisitos_resumo", "orgao_sigla", "municipio"):
        if e.get(key) is not None and not isinstance(e.get(key), str):
            errs.append(f"{where}: {key} deve ser texto ou null")
    if e.get("esfera") not in ESFERAS:
        errs.append(f"{where}: esfera inválida {e.get('esfera')!r}")
    if e.get("uf") is not None and not (isinstance(e["uf"], str) and UF_RE.match(e["uf"])):
        errs.append(f"{where}: uf deve ser sigla de 2 letras maiúsculas ou null")
    for key in ("data_publicacao", "data_prova"):
        if e[key] is not None and not _is_date(e[key]):
            errs.append(f"{where}: {key} deve ser data ISO AAAA-MM-DD ou null")
    if not _is_date(e["atualizado_em"]):
        errs.append(f"{where}: atualizado_em deve ser data ISO AAAA-MM-DD")
    for key in ("vagas_imediatas", "vagas_cadastro_reserva"):
        v = e[key]
        if v is not None and (not isinstance(v, int) or isinstance(v, bool) or v < 0):
            errs.append(f"{where}: {key} deve ser inteiro >= 0 ou null")
    for key in ("salario_brl", "taxa_inscricao_brl"):
        v = e[key]
        if v is not None and (not isinstance(v, (int, float))
                              or isinstance(v, bool) or v < 0):
            errs.append(f"{where}: {key} deve ser número >= 0 ou null")

    insc = e["inscricoes"]
    if not isinstance(insc, dict) or set(insc) != {"inicio", "fim"}:
        errs.append(f"{where}: inscricoes deve ser {{inicio, fim}}")
        insc = {"inicio": None, "fim": None}
    for key in ("inicio", "fim"):
        if insc[key] is not None and not _is_date(insc[key]):
            errs.append(f"{where}: inscricoes.{key} deve ser data ISO ou null")
    if _is_date(insc["inicio"]) and _is_date(insc["fim"]) and insc["inicio"] > insc["fim"]:
        errs.append(f"{where}: inscricoes.inicio depois de inscricoes.fim")
    if _is_date(insc["fim"]) and _is_date(e["data_prova"]) and insc["fim"] > e["data_prova"]:
        errs.append(f"{where}: inscricoes.fim depois de data_prova")

    if not _is_url(e["link_oficial"]):
        errs.append(f"{where}: link_oficial deve ser URL http(s) do órgão/banca")
    if e["status"] not in STATUS:
        errs.append(f"{where}: status inválido {e['status']!r}")
    if not isinstance(e["notas"], str):
        errs.append(f"{where}: notas deve ser texto (explique todo null incerto)")

    fontes = e["fontes"]
    if not isinstance(fontes, list) or not fontes:
        errs.append(f"{where}: fontes deve ter ao menos 1 fonte")
    else:
        for i, f in enumerate(fontes):
            if not isinstance(f, dict) or set(f) != {"titulo", "url", "acessado_em"}:
                errs.append(f"{where}: fontes[{i}] deve ter titulo, url, acessado_em")
                continue
            if not isinstance(f["titulo"], str) or len(f["titulo"].strip()) < 3:
                errs.append(f"{where}: fontes[{i}].titulo vazio")
            if not _is_url(f["url"]):
                errs.append(f"{where}: fontes[{i}].url inválida")
            if not _is_date(f["acessado_em"]):
                errs.append(f"{where}: fontes[{i}].acessado_em deve ser data ISO")

    # Coerência por status: edital publicado exige o básico; sem edital exige nulls.
    if e["status"] in ("edital_publicado", "inscricoes_abertas",
                       "inscricoes_encerradas", "prova_realizada", "homologado"):
        for key in ("cargo", "banca", "edital_numero", "data_publicacao"):
            if not e[key]:
                errs.append(f"{where}: status {e['status']} exige {key} preenchido")
    if e["status"] == "sem_edital":
        for key in ("banca", "edital_numero", "vagas_imediatas",
                    "salario_brl", "data_prova"):
            if e[key] is not None:
                errs.append(f"{where}: sem_edital não pode ter {key} (use null + nota)")
        if not e["notas"].strip():
            errs.append(f"{where}: sem_edital exige nota explicando a situação")
    # Null incerto sem nota é chute disfarçado.
    uncertain = [k for k in ("vagas_imediatas", "salario_brl", "data_prova",
                             "banca") if e[k] is None]
    if uncertain and not e["notas"].strip():
        errs.append(f"{where}: campos null {uncertain} exigem explicação em notas")
    return errs


def validate_dataset(data):
    if not isinstance(data, list) or not data:
        return ["dataset: deve ser uma lista JSON não vazia de editais"]
    errs, seen = [], set()
    for i, e in enumerate(data):
        label = e.get("id", f"#{i}") if isinstance(e, dict) else f"#{i}"
        errs += validate_entry(e, where=str(label))
        if isinstance(e, dict) and e.get("id") in seen:
            errs.append(f"{label}: id duplicado")
        if isinstance(e, dict):
            seen.add(e.get("id"))
    return errs


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else DEFAULT
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERRO: não consegui ler {path}: {exc}")
        return 1
    # Aceita um objeto único (exemplo) ou a lista do dataset.
    errs = validate_dataset(data if isinstance(data, list) else [data])
    if errs:
        print(f"INVÁLIDO: {path} ({len(errs)} erro(s))")
        for err in errs:
            print(f"  - {err}")
        return 1
    n = len(data) if isinstance(data, list) else 1
    print(f"OK: {path} — {n} edital(is) válido(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
