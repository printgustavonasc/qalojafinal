# Testes exploratórios

Auditoria manual da Loja Admin Joga Junto em homologação, realizada em **09/12/2026**. Os cenários em Gherkin descrevem as interações observadas e os comportamentos esperados. A cobertura se limita aos cinco cenários relatados. A regressão funcional das automações revisadas permanece pendente.

## BUG-EXP-001 — Falha na autenticação social

**Objetivo.** Verificar o início da autenticação social com o formulário convencional vazio.

```gherkin
# language: pt
Funcionalidade: Autenticação social
  Esquema do Cenário: Iniciar a autenticação com um provedor social
    Dado que estou na tela de login com o formulário convencional vazio
    Quando seleciono a opção de entrar com <provedor>
    Então o fluxo de autenticação do provedor deve ser iniciado

    Exemplos:
      | provedor |
      | Google   |
      | Facebook |
```

- **Resultado esperado.** A opção selecionada inicia o fluxo social sem exigir o preenchimento do formulário convencional.
- **Resultado obtido.** Ao selecionar Google ou Facebook, a interface exibiu “Digite um e-mail válido” e o fluxo social não iniciou.
- **Severidade.** Moderada.
- **Impacto.** O usuário fica impedido de iniciar a autenticação pelo provedor escolhido nessa condição.
- **Evidência.** [BUG-EXP-001.png](evidencias-publicas/BUG-EXP-001.png)

## BUG-EXP-002 — Falha de responsividade

**Objetivo.** Verificar se os elementos do cabeçalho e o botão Adicionar permanecem visíveis ao reduzir a área de visualização.

```gherkin
# language: pt
Funcionalidade: Responsividade do painel
  Cenário: Visualizar o painel em 715 por 969 pixels
    Dado que estou no painel
    Quando reduzo o viewport para 715 por 969 pixels
    Então os elementos do cabeçalho e o botão Adicionar devem permanecer totalmente visíveis
```

- **Resultado esperado.** Os controles permanecem inteiramente visíveis no viewport avaliado.
- **Resultado obtido.** Elementos do cabeçalho e o botão Adicionar ficaram parcialmente cortados a 715 × 969 pixels.
- **Severidade.** Moderada.
- **Impacto.** O corte reduz a visibilidade dos controles e dificulta o acesso às ações do painel.
- **Evidência.** [BUG-EXP-002.png](evidencias-publicas/BUG-EXP-002.png)

## BUG-EXP-003 — Ausência de feedback na listagem

**Objetivo.** Verificar como o painel informa a falha de carregamento da listagem.

```gherkin
# language: pt
Funcionalidade: Feedback da listagem
  Cenário: Receber uma falha ao carregar os produtos
    Dado que estou no painel
    Quando a requisição de listagem retorna HTTP 403
    Então o painel deve informar que houve uma falha de carregamento
```

- **Resultado esperado.** O painel exibe uma mensagem que identifica a falha no carregamento dos produtos.
- **Resultado obtido.** A requisição falhou com HTTP 403 e o painel exibiu uma área vazia sem mensagem explicativa. A cobertura ficou restrita à falha HTTP 403. O comportamento de uma listagem legitimamente vazia ficou sem validação.
- **Severidade.** Baixa.
- **Impacto.** O usuário não consegue distinguir ausência de produtos de falha de carregamento.
- **Evidência.** A captura mostra a área vazia do painel. [BUG-EXP-003.png](evidencias-publicas/BUG-EXP-003.png)

## BUG-EXP-004 — Colapso da interface ao interagir com o botão Perfil

**Objetivo.** Verificar se o painel permanece renderizado ao interagir com o botão Perfil.

```gherkin
# language: pt
Funcionalidade: Interação com o botão Perfil
  Esquema do Cenário: Interagir com o controle de perfil
    Dado que estou no painel com o botão Perfil visível
    Quando interajo com o botão Perfil por <ação>
    Então o painel deve permanecer renderizado e utilizável

    Exemplos:
      | ação               |
      | passagem do cursor |
      | clique             |
```

- **Resultado esperado.** O painel continua visível e utilizável após a interação.
- **Resultado obtido.** Ao passar o cursor ou clicar no botão Perfil, a interface ficou completamente branca e exigiu recarregamento. O Console registrou a exceção React não tratada `Minified React Error #152`, associada ao componente `NavigationMenuViewport.Slottable`. A causa raiz exata ficou sem confirmação.
- **Severidade.** Alta.
- **Impacto.** O painel fica indisponível até que o usuário recarregue a página.
- **Evidência.** A cópia pública oculta apenas o endereço de e-mail no Console. O original permanece no ambiente local. [BUG-EXP-004.png](evidencias-publicas/BUG-EXP-004.png)

## BUG-EXP-005 — Inconsistência textual na tela de registro

**Objetivo.** Verificar se o título lateral corresponde à finalidade da página de criação de conta.

```gherkin
# language: pt
Funcionalidade: Registro de usuários
  Cenário: Abrir a página de criação de conta
    Quando acesso a página de criação de conta
    Então o título lateral deve indicar o registro de usuários
```

- **Resultado esperado.** O título lateral identifica a criação de uma conta.
- **Resultado obtido.** O título lateral exibiu “Cadastre um produto” na tela de registro de usuários.
- **Severidade.** Baixa.
- **Impacto.** A mensagem pode confundir o usuário sobre a finalidade da página.
- **Evidência.** [BUG-EXP-005.png](evidencias-publicas/BUG-EXP-005.png)
