# editais-metadados

Metadados abertos de editais de concursos públicos do Brasil — órgão, cargo,
banca, vagas, salário, inscrições, data da prova, link oficial e status — em
JSON validado. Feito para apps, planilhas, bots de alerta e estudos consumirem
sem raspar PDF nem republicar conteúdo de banca.

**[English version](README.en.md)**

> **O que este repositório NÃO é:** não tem banco de questões, não republica
> provas, gabaritos nem o texto dos editais, e não substitui a fonte oficial.
> É só a ficha factual de cada concurso, com o link para conferir na origem.

## Dataset inicial (atualizado em 30/12/2026)

| id | Órgão / cargo | Banca | Vagas | Prova | Status |
|---|---|---|---|---|---|
| `gmi-imperatriz-2026-guarda-municipal` | GMI Imperatriz (MA) — Guarda Municipal, Edital 001/2026 | FSADU | 30 + 50 CR | 04/04/2027 | edital publicado |
| `pc-to-2026-oficial-investigador` | PC-TO — Oficial Investigador, Edital 1/2026 | Cebraspe | 323 | 25/04/2027 | edital publicado |
| `pf-sem-edital-2026` | Polícia Federal | — | — | — | sem edital* |
| `prf-sem-edital-2026` | Polícia Rodoviária Federal | — | — | — | sem edital* |

\* Até 30/12/2026 não foi localizado edital novo nem autorização para PF/PRF;
os campos desconhecidos ficam `null` com nota explicando — pedido de vagas ou
criação de cargos **não** vira número de vagas aqui. Veja `notas` em
[`data/editais.json`](data/editais.json).

## Como usar

```bash
python3 scripts/validate.py            # valida data/editais.json (stdlib, sem rede)
python3 -m unittest discover -s tests -v
```

Consumindo de outro projeto: leia [`data/editais.json`](data/editais.json)
(lista de objetos) e valide contra [`schema/edital.schema.json`](schema/edital.schema.json)
(JSON Schema draft 2020-12). Datas são ISO `AAAA-MM-DD`; dinheiro é número em
BRL (`salario_brl`, `taxa_inscricao_brl`); campo desconhecido é `null`, nunca
`0` nem chute — a explicação vai em `notas`.

## Estrutura

```
data/editais.json            dataset (lista de fichas)
schema/edital.schema.json    JSON Schema de uma ficha
examples/edital.exemplo.json exemplo fictício para copiar
scripts/validate.py          validador (Python stdlib, sem dependências)
tests/test_validate.py       testes do validador e do dataset
```

## Regras de ouro dos dados

1. **Só com link oficial** — página do órgão ou da banca organizadora.
   Blog de curso, notícia e rede social servem para descobrir, não como fonte.
2. **Incerto = `null` + nota.** Nunca invente vaga, salário ou data.
3. **Salário é o da fonte** (base/subsídio inicial); adicional vai em `notas`.
4. **Status honesto:** `sem_edital`, `aguardando_autorizacao`, `autorizado`,
   `edital_publicado`, `inscricoes_abertas`, `inscricoes_encerradas`,
   `prova_realizada`, `homologado`, `suspenso`, `cancelado`.

Quer adicionar ou corrigir um edital? Veja [CONTRIBUTING.md](CONTRIBUTING.md).

## Licença

[MIT](LICENSE) © 2026 Brenno. Os dados factuais apontam para as fontes
oficiais citadas em cada ficha; confira sempre o edital na origem antes de
se inscrever ou pagar qualquer taxa.
