# Squad No Bug

Trabalho de conclusão de curso de Qualidade de Software sobre a Loja Admin Joga Junto, em homologação. Consulte os [resultados de API](docs/RESULTADOS-API.md), os [defeitos registrados](docs/BUG-REPORT.md) e as [evidências para publicação](docs/evidencias-publicas/README.md).

**Parecer sobre a plataforma: NO-GO preliminar.** A falha de integração JWT bloqueou a listagem pelo painel, e a API persistiu um produto com preço negativo. Também foram observados erros HTTP 500 em cadastros com entradas inválidas. A bateria de API e integração registrou quatro defeitos confirmados e duas divergências de contrato. [Registro de defeitos](docs/BUG-REPORT.md)

## Tecnologias e estrutura

| Tecnologia | Arquivos e finalidade |
| --- | --- |
| Postman, Newman e reporter HTML Extra | `JogaJunto_Smoke_Tests.postman_collection.json` e `rodar_testes.sh` executam e geram relatórios da suíte de API. |
| JavaScript e Node.js 22 | `uc02-cadastro.js`, `uc03-listagem.js`, `uc04-exclusao.js` e `diagnostico-jwt.js` cobrem cenários de API com `fetch`. |
| Python 3.14, Selenium WebDriver e pandas | `tests/test_e2e.py` executa a suíte de interface com Page Objects de `pages/`. O script legado `automacao_loja_corrigida.py` usa pandas. |
| GitHub Actions | `.github/workflows/smoke-tests.yml` define o Health Check manual. |

A fixture `fixtures/produto.png` é um PNG de teste gerado por código com formas geométricas próprias. A documentação e os extratos públicos ficam em `docs/`. Os relatórios e as capturas brutas ficam localmente em `relatorios/` e `evidencias/`, ignorados pelo Git.

## Resultados históricos

- **API** — na primeira bateria Newman foram executados 9 cenários, com 5 aprovados e 4 reprovados. Passaram 26 de 31 asserções (83,9%). Os resultados dos scripts complementares estão na [consolidação de API](docs/RESULTADOS-API.md).
- **E2E, primeira execução** — login aprovado, listagem reprovada com HTTP 403, cadastro e preço negativo inconclusivos por tempo excedido na interação. Busca, edição e exclusão ficaram bloqueadas. [Extrato da primeira execução](docs/evidencias-publicas/e2e-resultados-v1.json)
- **E2E, execução seguinte** — login aprovado. Listagem e cadastro reprovados com HTTP 403. O cenário de preço negativo também recebeu 403 e ficou bloqueado, com persistência sem verificação. Busca, edição e exclusão continuaram bloqueadas. [Extrato da execução seguinte](docs/evidencias-publicas/e2e-resultados.json)
- **Exploratórios** — a auditoria manual de 09/12/2026 registrou cinco achados em autenticação social, responsividade, feedback da listagem, interação com o botão Perfil e texto da tela de registro. A versão pública da captura do botão Perfil tem o e-mail do Console ocultado. [Testes exploratórios](docs/TESTES-EXPLORATORIOS.md)

Os resultados acima são de execuções anteriores. Os scripts, a collection e o workflow revisados passaram por verificações estáticas. A regressão funcional da versão revisada permanece pendente.

## Reprodução em homologação

Execute os comandos a partir da raiz. As rotinas completas cadastram contas e produtos de teste e podem excluir produtos criados na própria execução. Use somente o ambiente e contas de teste autorizados.

- **Newman** — com Node.js 22, execute `npm ci` e depois `bash rodar_testes.sh`. A collection gera a conta de teste durante o cadastro e usa `fixtures/produto.png` como arquivo multipart. No Postman, importe a collection em um ambiente limpo, selecione a fixture quando necessário e execute as pastas na ordem. Produtos dependem de autenticação e alguns cenários dependem do ID obtido na listagem. Confira os cenários pulados e evite exportar valores de sessão da collection.
- **UC02 a UC04** — defina `QA_PASSWORD` no ambiente. Rode `node uc02-cadastro.js` e passe o diretório exibido para `node uc03-listagem.js CAMINHO` e `node uc04-exclusao.js CAMINHO`. UC04 precisa que os dois produtos tenham sido confirmados na listagem do UC02. `node diagnostico-jwt.js` usa uma conta descartável própria e a mesma variável de senha.
- **Selenium** — use Python 3.14 e um Chrome ou Chromium compatível com o ChromeDriver. Crie um ambiente virtual e instale `python -m pip install -r requirements.txt`. Defina `QA_EMAIL` e `QA_PASSWORD` para uma conta QA existente e execute `python -m tests.test_e2e`. Se a senha estiver ausente, o script a solicita no terminal. O script legado `python automacao_loja_corrigida.py` cobre CT-04 e CT-05 com uma conta própria. Se o driver estiver ausente do PATH, o Selenium Manager pode precisar baixá-lo.
- **GitHub Actions** — o disparo manual executa somente o Health Check. O artefato omite cabeçalhos e corpos das requisições e respostas.

Relatórios novos e evidências brutas ficam em pastas ignoradas. Revise cada arquivo antes de incluí-lo no conjunto público.
