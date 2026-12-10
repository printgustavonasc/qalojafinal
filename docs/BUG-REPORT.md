# Registro consolidado de defeitos — Squad No Bug

**Ambiente:** Loja Admin / API Joga Junto — homologação  
**Data:** 09/12/2026  
**Escopo:** achados da bateria de API e diagnóstico de integração frontend/API e achados exploratórios de interface.  
**Status:** consolidação da etapa principal de API; severidades propostas conforme impacto observado.

| ID | Título | Severidade proposta | Situação |
|---|---|---|---|
| BUG-005 | HTTP 200 em operações rejeitadas | Média | Divergência confirmada frente ao plano; contrato a revisar |
| BUG-006 | HTTP 500 ao cadastrar usuário sem senha | Alta | Confirmado |
| BUG-007 | JWT enviado sem Bearer pelo frontend | Crítica | Confirmado na listagem |
| BUG-008 | Cadastro e persistência de preço negativo | Crítica | Confirmado |
| BUG-009 | HTTP 500 em cadastro de produtos inválidos | Alta | Confirmado |
| BUG-010 | Sucesso informado na exclusão de produto inexistente | Baixa | Divergência frente ao plano; contrato a revisar |

**Total da bateria de API e integração:** 4 defeitos confirmados + 2 inconsistências semânticas. IDs mantidos conforme numeração adotada durante a investigação. Não representam seis causas raiz independentes comprovadas.

## BUG-005 — HTTP 200 em operações rejeitadas

**Rastreabilidade:** UC01/UC05; AUTH-002, AUTH-004, AUTH-006; `POST /login`, `POST /register`.

```gherkin
Cenário: Operação de autenticação ou cadastro rejeitada
  Dado que informo senha incorreta, usuário inexistente ou e-mail duplicado
  Quando envio a requisição correspondente
  Então a API deve rejeitar a operação com mensagem clara e código HTTP adequado ao plano
```

**Obtido:** HTTP 200 com mensagens `Senha incorreta`, `Usuario nao encontrado com email informado` ou `Usuario ja existente com email informado`. Não foi demonstrado acesso indevido ou cadastro duplicado efetivo.

**Impacto:** consumidores da API podem interpretar uma rejeição como sucesso. **Nota:** viola os códigos esperados pelo plano CT-01/CT-09 do squad; contrato oficial ainda não confrontado integralmente. Agrupamento por comportamento, não por causa raiz demonstrada.

**Evidências:** [AUTH-002 — cenário](evidencias-publicas/AUTH-002-01.png) e [resposta](evidencias-publicas/AUTH-002-02.png), [AUTH-004 — cenário](evidencias-publicas/AUTH-004-01.png) e [resposta](evidencias-publicas/AUTH-004-02.png), [AUTH-006 — cenário](evidencias-publicas/AUTH-006-01.png) e [resposta](evidencias-publicas/AUTH-006-02.png).

## BUG-006 — HTTP 500 no cadastro sem senha

**Rastreabilidade:** UC05; AUTH-005; `POST /register`.

```gherkin
Cenário: Cadastro sem campo obrigatório de senha
  Dado que preparo uma requisição de cadastro contendo apenas e-mail
  Quando envio a requisição ao endpoint de registro
  Então a API deve rejeitar a entrada de forma controlada
  E informar a ausência do campo obrigatório
```

**Esperado:** HTTP 4xx de validação (400 ou 422 segundo a collection). **Obtido:** HTTP 500, `{"error":"Erro ao registrar usuario"}`.

**Impacto:** tratamento inadequado de entrada inválida e ausência de feedback específico. Causa interna não confirmada. **Evidência:** [AUTH-005 — cenário](evidencias-publicas/AUTH-005-01.png) e [resposta](evidencias-publicas/AUTH-005-02.png).

## BUG-007 — Integração incorreta do JWT

**Rastreabilidade:** UC01/UC02/UC03; requisição `GET /` do painel e diagnóstico `diagnostico-jwt.js`.

```gherkin
Cenário: Consultar produtos após login válido
  Dado que efetuei login com sucesso no painel administrativo
  Quando o frontend solicita a listagem de produtos
  Então deve enviar a autenticação no formato aceito pela API
  E a listagem deve ser carregada com sucesso
```

**Obtido:** frontend envia token sem Bearer; HTTP 403, `Jwt token not valid.`; comportamento repetido após novo login. No teste controlado com o mesmo token, `Authorization: Bearer TOKEN` retornou 200 e `[]`, enquanto `Authorization: TOKEN` retornou 403.

**Impacto:** impede o carregamento do catálogo pelo painel. O cadastro web também retornou 403, enquanto o cadastro direto autenticado funcionou; forte evidência de causa compartilhada, sem necessidade de contar outro bug pela mesma integração.

**Causa demonstrada para listagem:** incompatibilidade do formato de autenticação. **Recomendação:** padronizar o header e realizar regressão dos fluxos protegidos.

**Evidências:** requisição (captura local, fora da versão pública), resposta (captura local, fora da versão pública), experimento (captura local, fora da versão pública).

## BUG-008 — Persistência de preço negativo

**Rastreabilidade:** UC02; UC02-02 e UC02-06; `POST /` e `GET /`.

```gherkin
Cenário: Cadastro com preço negativo
  Dado que estou autenticado e preparo um produto com preço -50.00
  Quando envio os dados de cadastro à API
  Então a operação deve ser rejeitada por violar a regra de preço positivo
  E o produto inválido não deve ser persistido
```

**Obtido:** HTTP 200, `Produto cadastrado com sucesso!`; a listagem subsequente retornou HTTP 200, encontrou o produto e confirmou preço armazenado `-50.00`.

**Impacto:** comprometimento da integridade financeira do catálogo e potencial prejuízo caso o valor seja utilizado em operações comerciais. Não foi demonstrada venda efetiva. **Recomendação:** validar preço no backend antes da persistência.

**Evidência:** [persistência negativa — relatório](evidencias-publicas/uc02-cadastro.json).

## BUG-009 — HTTP 500 no cadastro de produtos inválidos

**Rastreabilidade:** UC02; UC02-03 e UC02-04; `POST /`.

```gherkin
Esquema do Cenário: Cadastro com entrada inválida
  Dado que estou autenticado e preparo um produto com <entrada>
  Quando envio a requisição de cadastro
  Então a API deve rejeitar a entrada com erro de validação controlado
  E retornar mensagem relacionada ao campo inválido

  Exemplos:
    | entrada           |
    | preço não numérico |
    | nome ausente       |
```

**Obtido:** HTTP 500 e `{"error":"Erro ao fazer login"}` nos dois cenários. **Impacto:** feedback incompatível com a operação e tratamento inadequado de entradas inválidas. Não foi verificada persistência dessas duas entradas. Agrupamento por sintoma; causa interna não comprovada.

**Evidência:** [relatório de cadastro](evidencias-publicas/uc02-cadastro.json).

## BUG-010 — Sucesso informado em exclusão repetida

**Rastreabilidade:** UC04; CT-08 do plano; `DELETE /{produtoId}`.

```gherkin
Cenário: Excluir novamente um produto de teste removido
  Dado que excluí meu produto e confirmei sua ausência na listagem
  Quando solicito novamente a exclusão do mesmo ID
  Então a API deve tratar a ausência conforme o contrato da operação
```

**Esperado pelo plano do squad:** HTTP 404. **Obtido:** HTTP 200 e `Produto deletado com sucesso!` para o produto 206 previamente removido.

**Impacto:** mensagem potencialmente enganosa para consumidores. A idempotência de DELETE é compatível com respostas de sucesso repetidas; portanto, manter como inconsistência até confirmar o contrato. **Evidência:** [resumo UC04 — relatório](evidencias-publicas/uc04-exclusao.json).

## Achados exploratórios de interface

A auditoria manual de 09/12/2026 registrou cinco achados adicionais. Os cenários, impactos e evidências estão no [relatório de testes exploratórios](TESTES-EXPLORATORIOS.md).

| ID | Título | Severidade |
| --- | --- | --- |
| BUG-EXP-001 | Falha na autenticação social | Moderada |
| BUG-EXP-002 | Falha de responsividade | Moderada |
| BUG-EXP-003 | Ausência de feedback na listagem | Baixa |
| BUG-EXP-004 | Colapso da interface ao interagir com o botão Perfil | Alta |
| BUG-EXP-005 | Inconsistência textual na tela de registro | Baixa |

BUG-EXP-003 registra a falta de feedback na interface diante do HTTP 403 associado à falha de integração já registrada em BUG-007. O 403 continua contabilizado em BUG-007. O achado exploratório descreve o comportamento visível do painel, com o estado vazio legítimo ainda sem validação.

## Conciliação com os materiais anteriores do squad

O relatório de três páginas recebido do squad registrava BUG-001 (cadastro web com 403), BUG-002 (preço negativo bloqueado com 403), BUG-003 (atributo GET do formulário de login) e BUG-004 (imagens com 404).

| Registro anterior | Tratamento nesta consolidação |
|---|---|
| BUG-001 | Associar ao BUG-007; evitar dupla contagem da falha de integração. |
| BUG-002 | Validação web inicialmente inconclusiva por 403; BUG-008 confirma violação no backend, não necessariamente ausência de validação na UI. Feedback web fica para revisão E2E. |
| BUG-003 | Não confirmado: atributo HTML não comprova método HTTP efetivamente utilizado. |
| BUG-004 | Achado anterior do squad. A validação específica das imagens com HTTP 404 permanece pendente. |

O dossiê de 13 páginas também apresenta IDs BUG-UC-* e hipóteses de defeitos. BUG-008 corresponde parcialmente ao BUG-UC-004 (somente preço negativo foi comprovado); BUG-010 corresponde ao comportamento semântico do BUG-UC-010; BUG-005 diverge do HTTP 500 descrito no BUG-UC-003 para login inválido. Não assumir equivalência de rotas não documentadas, nem confirmar os demais registros sem evidências.

## Priorização recomendada

1. Corrigir BUG-007 (operação do painel) e BUG-008 (integridade financeira).
2. Corrigir BUG-006 e BUG-009 (validação e tratamento de erros).
3. Alinhar contratos e mensagens de BUG-005 e BUG-010.
4. Executar regressão e completar a cobertura pendente.

**Parecer preliminar:** NO-GO. Consulte o [inventário das evidências públicas](evidencias-publicas/README.md).
