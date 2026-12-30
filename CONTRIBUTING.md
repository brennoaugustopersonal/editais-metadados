# Contribuindo

Obrigado por ajudar a manter as fichas corretas. A regra que sustenta este
repositório é simples: **só entra dado com link oficial, e incerto é `null`
com nota — nunca chute.**

## Adicionar um edital novo

1. Abra a **página oficial** do concurso: site do órgão (ex.: `*.gov.br`,
   prefeitura) ou da banca organizadora (ex.: Cebraspe, FSADU, FGV).
   Blog de curso, notícia, Instagram e "site de concurso" **não** são fonte —
   servem só para você descobrir que o edital saiu.
2. Copie [`examples/edital.exemplo.json`](examples/edital.exemplo.json),
   apague o campo `_aviso` e preencha **só o que a fonte oficial diz**:
   - `id`: kebab-case estável, ex.: `pc-to-2026-oficial-investigador`
     (órgão-ano-cargo). Não reutilize id de outro concurso.
   - `vagas_imediatas` / `vagas_cadastro_reserva`: inteiros, ou `null` se o
     edital não disser. Pedido de vagas e criação de cargos não são vagas.
   - `salario_brl`: valor inicial da fonte (base/subsídio). Adicional,
     gratificação e "pode chegar a" vão em `notas`, não somados.
   - Datas em ISO `AAAA-MM-DD`. Sem data definida = `null`.
   - `link_oficial`: a página oficial do concurso (não a home genérica,
     se houver página específica).
   - `fontes`: ao menos uma, com `titulo`, `url` e `acessado_em` (hoje).
   - `notas`: explique todo `null`, o que o salário inclui/não inclui e
     qualquer divergência entre fontes.
   - `atualizado_em`: hoje.
3. Acrescente o objeto à lista em [`data/editais.json`](data/editais.json),
   mantendo a ordem por `id` quando possível.
4. Valide localmente (sem instalar nada — só Python 3.10+):

   ```bash
   python3 scripts/validate.py
   python3 -m unittest discover -s tests -v
   ```

5. Abra o PR citando o link oficial no corpo e marcando o checklist do
   template. Quem revisa vai abrir o link e conferir número por número.

## Corrigir uma ficha existente

Retificação mudou data/vaga/taxa? Atualize o campo, `atualizado_em` e
`fontes` (adicione a retificação), e diga no PR o que mudou e onde está na
fonte oficial. Não apague a nota antiga se ela ainda explicar um `null`.

## O que NÃO entra (PR será recusado)

- Questões, provas, gabaritos, conteúdo programático copiado ou texto do
  edital republicado — aqui é só metadado com link.
- Número sem fonte oficial, "previsão" de vaga/salário/data como se fosse fato.
- Link de inscrição que não seja do órgão/banca (golpe de falso concurso é
  comum; na dúvida, não adicione).
- Dados pessoais de candidatos, listas de aprovados com documento etc.

## Status: qual usar

| status | quando |
|---|---|
| `sem_edital` | não há edital nem autorização localizada (campos = `null` + nota) |
| `aguardando_autorizacao` | pedido em análise, sem portaria de autorização |
| `autorizado` | autorização publicada, edital ainda não |
| `edital_publicado` | edital saiu, inscrições ainda não abriram |
| `inscricoes_abertas` / `inscricoes_encerradas` | conforme o calendário oficial |
| `prova_realizada` | prova aplicada, resultado final pendente |
| `homologado` | resultado final homologado |
| `suspenso` / `cancelado` | conforme ato oficial |

Sem certeza do status? Use o mais conservador e explique em `notas`.
