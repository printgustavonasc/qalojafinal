# Resultados da auditoria de API — Squad No Bug

**Projeto:** Loja Admin — Instituto Joga Junto  
**Data da execução:** 09/12/2026  
**Ambiente:** homologação — `https://apipf.jogajuntoinstituto.org`  
**Ferramentas:** Newman 6.2.3, Node.js 22.23.1, JavaScript (fetch), DevTools e Swagger.  
**Parecer preliminar:** NO-GO — cobertura parcial.

## 1. Resumo executivo

Os cinco casos de uso foram abordados, sem cobertura integral. A API permite autenticação, cadastro, listagem e exclusão de produtos nos cenários positivos testados. Entretanto, há falha de integração JWT no painel web, persistência de preço negativo e erros internos no tratamento de entradas inválidas.

Foram registrados quatro defeitos confirmados e duas inconsistências semânticas para revisão. Os achados do relatório anterior do squad não são somados automaticamente a essa contagem.

## 2. Execução Newman — primeira bateria

| Módulo | Cenários | Aprovados | Reprovados | Asserções aprovadas/total |
|---|---:|---:|---:|---:|
| Health Check | 1 | 1 | 0 | 3/3 |
| Autenticação | 6 | 2 | 4 | 17/22 |
| Produtos sem token | 2 | 2 | 0 | 6/6 |
| **Total** | **9** | **5** | **4** | **26/31** |

Taxa de aprovação das asserções: 83,9%. Os seis outros cenários da collection original não foram executados por ela nesta bateria; alguns comportamentos equivalentes foram avaliados pelos scripts JavaScript. Não somar as reexecuções ou os testes reaproveitados como cenários independentes.

| ID | Cenário | HTTP observado | Resultado |
|---|---|---:|---|
| API-001 | Disponibilidade | 200 | PASS (784 ms) |
| AUTH-003 | Cadastro válido | 200 | PASS |
| AUTH-004 | E-mail duplicado | 200 | FAIL — operação rejeitada no corpo, status inadequado ao plano |
| AUTH-005 | Cadastro sem senha | 500 | FAIL — BUG-006 |
| AUTH-001 | Login válido | 200 | PASS |
| AUTH-002 | Senha incorreta | 200 | FAIL — operação rejeitada no corpo, status inadequado ao plano |
| AUTH-006 | Usuário inexistente | 200 | FAIL — operação rejeitada no corpo, status inadequado ao plano |
| PROD-005 | Listagem sem token | 403 | PASS |
| PROD-006 | Cadastro sem token | 403 | PASS |

Evidências: [Health Check](evidencias-publicas/API-001.png), [resumo autenticação](evidencias-publicas/AUTH-RESUMO.png), [PROD-005 — relatório](evidencias-publicas/prod-005.html), [PROD-006 — relatório](evidencias-publicas/prod-006.html).

## 3. UC01 — Autenticação e segurança

- Login válido retorna JWT; credenciais inválidas são rejeitadas no corpo da resposta.
- A listagem e criação sem token foram bloqueadas.
- Experimento controlado com o mesmo JWT e endpoint: com `Bearer`, HTTP 200 e array vazio; sem `Bearer`, HTTP 403 e mensagem `Jwt token not valid.`.
- O frontend envia JWT sem prefixo na listagem; o erro persistiu após novo login. O cadastro pela interface também retornou 403.
- Tokens expirados/adulterados e demais controles de autorização não foram validados integralmente.

**Parecer:** NO-GO preliminar devido ao bloqueio operacional da integração. Evidência: diagnóstico JWT (captura local, fora da versão pública).

## 4. UC02 — Cadastro de produtos

| ID | Cenário | HTTP | Resultado consolidado |
|---|---|---:|---|
| UC02-01 | Cadastro válido | 200 | PASS — persistência confirmada por UC02-05 |
| UC02-02 | Preço negativo | 200 | FAIL — sucesso indevido confirmado por UC02-06 |
| UC02-03 | Preço não numérico | 500 | FAIL |
| UC02-04 | Nome ausente | 500 | FAIL |
| UC02-05 | Persistência válida | 200 | PASS |
| UC02-06 | Persistência de preço negativo | 200 | FAIL — preço armazenado `-50.00` |

Resultado consolidado: 2 aprovações e 4 reprovações. O script original apresenta status intermediários que foram reclassificados após a verificação de persistência. A categoria utilizada foi Roupas, com imagem PNG e autenticação Bearer. Outras regras, como estoque, não foram validadas.

**Parecer:** NO-GO. Evidência: [relatório JSON de cadastro e persistência](evidencias-publicas/uc02-cadastro.json).

## 5. UC03 — Listagem e busca

| Cenário | Resultado |
|---|---|
| Listagem autenticada | PASS — HTTP 200 |
| Presença dos campos esperados pela collection | PASS |
| Valores dos produtos de teste recuperados | PASS — verificação observacional |
| Busca de produto existente na interface | BLOQUEADO — falha JWT |
| Busca de produto inexistente na interface | BLOQUEADO — falha JWT |
| Consulta por ID e filtros na API | Não testados — não documentados no Swagger observado |

A presença de campos não equivale a validação completa de JSON Schema. A busca não foi executada conclusivamente. O preço negativo é o mesmo BUG-008, não um novo defeito.

**Parecer:** NO-GO para operação pelo painel; listagem direta pela API funcional no cenário testado. Evidência: [resumo — relatório](evidencias-publicas/uc03-listagem.json).

## 6. UC04 — Edição e exclusão

| Cenário | Resultado |
|---|---|
| Edição de produto | Não testado — PUT/PATCH não documentados |
| Preservação de campos após edição | Não testado |
| Exclusão dos produtos próprios 206 e 207 | PASS — ausência confirmada na listagem |
| Persistência da exclusão | PASS |
| Exclusão repetida de produto removido | FAIL perante CT-08 do plano (espera 404); contrato da API a revisar |
| Exclusão sem token | Não executado |

**Parecer:** parcialmente validado. A exclusão repetida retornou 200 e mensagem de sucesso; idempotência pode justificar o status, mas a mensagem merece revisão. A limpeza dos dois produtos da conta reutilizada foi concluída; registros de execuções anteriores não foram integralmente limpos.

Evidências: Swagger (captura local, fora da versão pública), [relatório de exclusão](evidencias-publicas/uc04-exclusao.json).

## 7. UC05 — Gestão de usuários

Cadastro válido: PASS. Cadastro duplicado: rejeição no corpo com HTTP 200 (BUG-005). Cadastro sem senha: FAIL (BUG-006). Retorno do login: PASS quanto à ausência de senha/hash no objeto `user`, que contém somente ID e e-mail.

Listagem, consulta, edição e exclusão de usuários não foram testadas: endpoints não documentados no Swagger observado. A ausência de senha no login não comprova ausência de exposição em outras rotas.

**Parecer:** cobertura parcial, com defeitos de cadastro já registrados. Evidência: [asserções do login AUTH-001](evidencias-publicas/autenticacao.html). A captura prevista para UC05 não foi localizada.

## 8. Conclusão e limites

Recomenda-se NO-GO preliminar até corrigir a integração JWT e a validação financeira, tratar entradas inválidas e executar regressão. A etapa principal de API está encerrada. A cobertura de JSON Schema, edição, busca, gestão completa de usuários e segurança adicional permanece parcial ou pendente. Os [resultados históricos E2E](../README.md#resultados-históricos) estão resumidos no README.

Os [extratos e as capturas revisadas](evidencias-publicas/README.md) documentam a execução histórica.
