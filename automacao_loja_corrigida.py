import time
import secrets
from pathlib import Path
from uuid import uuid4
import pandas as pd
import shutil
from selenium.webdriver.chrome.service import Service
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://qalojafinal.jogajuntoinstituto.org"
PAUSA_PADRAO = 1.2
ROOT = Path(__file__).resolve().parent
IMAGEM_TESTE = ROOT / "fixtures" / "produto.png"


def respirar(segundos: float = PAUSA_PADRAO, mensagem: str = "") -> None:
    if mensagem:
        print(f"  -> {mensagem} ({segundos:.1f}s)", flush=True)
    time.sleep(segundos)


def clicar_seguro(driver: webdriver.Chrome, wait: WebDriverWait, locator: tuple) -> None:
    elemento = wait.until(EC.element_to_be_clickable(locator))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
    respirar(0.4, "Aguardando estabilidade antes do clique")
    try:
        elemento.click()
    except Exception:
        driver.execute_script("arguments[0].click();", elemento)


def preencher_seguro(driver: webdriver.Chrome, wait: WebDriverWait, locator: tuple, valor: str) -> None:
    campo = wait.until(EC.visibility_of_element_located(locator))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", campo)
    respirar(0.3, "Posicionado no campo")
    try:
        campo.clear()
        campo.send_keys(valor)
    except Exception:
        driver.execute_script(
            "arguments[0].focus(); arguments[0].value = arguments[1]; "
            "arguments[0].dispatchEvent(new Event('input', {bubbles: true}));",
            campo,
            valor,
        )


def gerar_massa_ct04_ct05() -> pd.DataFrame:
    ts = int(time.time())
    return pd.DataFrame([
        {
            "ct": "CT-04",
            "nome": f"Produto Negativo {ts}",
            "descricao": "Camisa branca tamanho P teste negativo",
            "preco": "-50.00",
            "frete": "15.00",
            "esperado_na_listagem": False,
        },
        {
            "ct": "CT-05",
            "nome": f"Produto Valido {ts}",
            "descricao": "Camisa branca tamanho P teste valido",
            "preco": "99.90",
            "frete": "15.00",
            "esperado_na_listagem": True,
        },
    ])


def criar_conta_e_entrar(driver: webdriver.Chrome, wait: WebDriverWait) -> tuple[str, str]:
    ts = int(time.time())
    email = f"admin_qa_{ts}@example.com"
    senha = "Qa!9-" + secrets.token_urlsafe(18)


    print(f">>> Acessando {BASE_URL}...", flush=True)
    driver.get(BASE_URL)

    clicar_seguro(
        driver,
        wait,
        (By.XPATH, "//*[contains(translate(normalize-space(.), 'REGISTRESE', 'registrese'), 'registre-se')]"),
    )

    campos_texto = driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[name='name'], input[name='nome']")
    if campos_texto:
        wait.until(EC.visibility_of(campos_texto[0])).send_keys(f"Admin QA {ts}")

    preencher_seguro(driver, wait, (By.CSS_SELECTOR, "input[type='email'], input[name='email']"), email)

    campos_senha = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "input[type='password']")))
    for campo in campos_senha:
        if campo.is_displayed():
            campo.clear()
            campo.send_keys(senha)

    clicar_seguro(
        driver,
        wait,
        (
            By.XPATH,
            "//button[@type='submit' or contains(translate(normalize-space(.), 'CADASTRARCRIARREGISTR', 'cadastrarcriarregistr'), 'cadastr') "
            "or contains(translate(normalize-space(.), 'CADASTRARCRIARREGISTR', 'cadastrarcriarregistr'), 'criar') "
            "or contains(translate(normalize-space(.), 'CADASTRARCRIARREGISTR', 'cadastrarcriarregistr'), 'registr')]",
        ),
    )

    botao_login = (By.XPATH, "//button[contains(normalize-space(.), 'Iniciar sessão')]")
    campo_email = (By.CSS_SELECTOR, 'input[placeholder="Digite seu e-mail"]')
    campo_senha = (By.ID, "outlined-adornment-password")
    painel = (By.XPATH, "//h1[normalize-space(.)='Backoffice JogaJunto']")
    painel_visivel = EC.visibility_of_element_located(painel)
    login_visivel = EC.all_of(
        EC.visibility_of_element_located(campo_email),
        EC.visibility_of_element_located(campo_senha),
        EC.visibility_of_element_located(botao_login),
    )

    try:
        tela = wait.until(EC.any_of(painel_visivel, login_visivel))
    except TimeoutException as erro:
        raise RuntimeError(
            "Após enviar o cadastro, a tela de login e o backoffice não apareceram. "
            "Verifique se o formulário de cadastro exibiu algum erro."
        ) from erro

    if isinstance(tela, list):
        print(">>> Preenchendo o login...", flush=True)
        preencher_seguro(driver, wait, campo_email, email)
        preencher_seguro(driver, wait, campo_senha, senha)

        try:
            print(">>> Aguardando o botão Iniciar sessão...", flush=True)
            wait.until(EC.element_to_be_clickable(botao_login)).click()
        except TimeoutException as erro:
            raise RuntimeError(
                "O botão Iniciar sessão não ficou disponível após preencher e-mail e senha."
            ) from erro

        try:
            wait.until(painel_visivel)
        except TimeoutException as erro:
            raise RuntimeError(
                "O clique em Iniciar sessão foi enviado, mas o backoffice não apareceu. "
                "Verifique a mensagem exibida pela loja após o login."
            ) from erro

    return email, senha


def executar_ct(driver: webdriver.Chrome, wait: WebDriverWait, row: pd.Series, run: Path) -> dict:
    print(f"\n--- Executando {row['ct']}: {row['nome']} ---", flush=True)
    try:
        clicar_seguro(
            driver,
            wait,
            (By.XPATH, "//button[contains(., 'Novo') or contains(., 'Cadastrar') or contains(., 'Adicionar')]"),
        )
        respirar(1.0, "Modal de produto aberto")

        preencher_seguro(driver, wait, (By.NAME, "name"), str(row["nome"]))
        respirar(0.5, "Nome preenchido")

        seletor_desc = "input[name='description'], textarea[name='description'], input[placeholder*='Camisa']"
        if driver.find_elements(By.CSS_SELECTOR, seletor_desc):
            preencher_seguro(driver, wait, (By.CSS_SELECTOR, seletor_desc), str(row["descricao"]))
            respirar(0.5, "Descrição preenchida")

        opcoes_cat = driver.find_elements(
            By.XPATH,
            "//form//*[normalize-space(text())='ROUPAS'] | //*[normalize-space(text())='ROUPAS']",
        )
        for opcao in opcoes_cat:
            if opcao.is_displayed():
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", opcao)
                respirar(0.3)
                try:
                    opcao.click()
                except Exception:
                    driver.execute_script("arguments[0].click();", opcao)
                respirar(0.5, "Categoria ROUPAS selecionada")
                break

        if driver.find_elements(By.NAME, "price"):
            preencher_seguro(driver, wait, (By.NAME, "price"), str(row["preco"]))
            respirar(0.5, "Preço preenchido")

        inputs_arquivo = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
        if inputs_arquivo:
            inputs_arquivo[0].send_keys(str(IMAGEM_TESTE))
            respirar(0.8, "Imagem anexada")

        inputs_restantes = driver.find_elements(
            By.CSS_SELECTOR,
            "form input[type='text'], form input[type='number'], form input:not([type])",
        )
        for campo in inputs_restantes:
            if campo.is_displayed() and not campo.get_attribute("value"):
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", campo)
                respirar(0.3)
                campo.send_keys(str(row["frete"]))
                respirar(0.5, f"Campo extra ({campo.get_attribute('name') or 'frete'}) preenchido")

        botoes_submit = driver.find_elements(By.CSS_SELECTOR, "form button[type='submit']")
        if not botoes_submit:
            botoes_submit = driver.find_elements(
                By.XPATH,
                "//form//button[not(contains(., 'ROUPAS')) and not(contains(., 'CALÇADOS')) and not(contains(., 'ACESSORIOS'))]",
            )

        if botoes_submit:
            btn_final = botoes_submit[-1]
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn_final)
            respirar(0.5, "Rolado até o botão de confirmar")
            try:
                btn_final.click()
            except Exception:
                driver.execute_script("arguments[0].click();", btn_final)
        else:
            raise RuntimeError("Botão final de envio do formulário não encontrado")

        respirar(2.0, "Aguardando envio do produto")

        driver.refresh()
        respirar(2.0, "Aguardando recarregamento da página (F5)")

        corpo = wait.until(EC.presence_of_element_located((By.TAG_NAME, "body"))).text
        encontrado = str(row["nome"]) in corpo
        if bool(row["esperado_na_listagem"]):
            status = "PASSOU" if encontrado else "FALHOU"
        else:
            status = "FALHOU" if encontrado else "INCONCLUSIVO"
    except Exception as e:
        print(f"  -> ERRO no {row['ct']}: {type(e).__name__} - {e}", flush=True)
        status = f"ERRO ({type(e).__name__})"

    evidencia = str(run / f"{row['ct']}.png")
    driver.save_screenshot(evidencia)
    respirar(0.8, f"Evidência salva em {evidencia}")

    driver.refresh()
    respirar(1.5)

    return {
        "ct": row["ct"],
        "produto": row["nome"],
        "status": status,
        "evidencia": evidencia,
    }


def main() -> None:
    print(">>> Gerando massa de dados...", flush=True)
    df_testes = gerar_massa_ct04_ct05()
    run = ROOT / "evidencias" / ("legado-" + uuid4().hex)
    run.mkdir(parents=True)
    if not IMAGEM_TESTE.is_file():
        raise RuntimeError("Fixture fixtures/produto.png ausente")

    print(">>> Abrindo o navegador Chrome...", flush=True)
    options = Options()
    options.add_argument("--start-maximized")
    browser = shutil.which("chromium-browser") or shutil.which("chromium") or shutil.which("google-chrome")
    if browser:
        options.binary_location = browser

    driver = webdriver.Chrome(
        service=Service(shutil.which("chromedriver")),
        options=options
    )
    wait = WebDriverWait(driver, 20)
    resultados = []

    try:
        email_criado, _ = criar_conta_e_entrar(driver, wait)
        print(f"Conta criada e autenticada: {email_criado}", flush=True)

        for _, row in df_testes.iterrows():
            resultados.append(executar_ct(driver, wait, row, run))
    finally:
        driver.quit()

    df_res = pd.DataFrame(resultados)
    df_res.to_csv(run / "resultado_ct04_ct05.csv", index=False, encoding="utf-8-sig")
    print("\n=== RESULTADO ===", flush=True)
    print(df_res.to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
