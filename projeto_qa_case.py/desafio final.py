import os
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://qalojafinal.jogajuntoinstituto.org"
PAUSA_PADRAO = 5.0  # Tempo de respiro (em segundos) entre ações; ajuste conforme preferir
os.makedirs("evidencias", exist_ok=True)


def gerar_massa_ct04_ct05() -> pd.DataFrame:
    ts = int(time.time())
    return pd.DataFrame([
        {
            "ct": "CT-04",
            "nome": f"Produto Negativo {ts}",
            "preco": "-50.00",
            "estoque": "5",
            "esperado_na_listagem": False,
        },
        {
            "ct": "CT-05",
            "nome": f"Produto Valido {ts}",
            "preco": "99.90",
            "estoque": "10",
            "esperado_na_listagem": True,
        },
    ])


def criar_conta_e_entrar(driver: webdriver.Chrome, wait: WebDriverWait) -> tuple[str, str]:
    ts = int(time.time())
    email = f"admin_qa_{ts}@teste.com"
    senha = f"Qa@{ts}"

    driver.get(BASE_URL)

    # 1. Clica em "Clique aqui e registre-se" na tela inicial
    link_registrar = wait.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//*[contains(translate(normalize-space(.), 'REGISTRESE', 'registrese'), 'registre-se')]"
        ))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", link_registrar)
    link_registrar.click()

    # 2. Preenche os campos do formulário de criação de conta
    campos_texto = driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[name='name'], input[name='nome']")
    if campos_texto:
        wait.until(EC.visibility_of(campos_texto[0])).send_keys(f"Admin QA {ts}")

    campo_email = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "input[type='email'], input[name='email']"))
    )
    campo_email.clear()
    campo_email.send_keys(email)

    campos_senha = wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "input[type='password']"))
    )
    for campo in campos_senha:
        if campo.is_displayed():
            campo.clear()
            campo.send_keys(senha)

    btn_criar = wait.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//button[@type='submit' or contains(translate(normalize-space(.), 'CADASTRARCRIARREGISTR', 'cadastrarcriarregistr'), 'cadastr') "
            "or contains(translate(normalize-space(.), 'CADASTRARCRIARREGISTR', 'cadastrarcriarregistr'), 'criar') "
            "or contains(translate(normalize-space(.), 'CADASTRARCRIARREGISTR', 'cadastrarcriarregistr'), 'registr')]"
        ))
    )
    btn_criar.click()

    # Aguarda concluir o cadastro (redirecionar ao login ou entrar direto no painel)
    time.sleep(2)

    # 3. Se voltou para a tela de login ("Iniciar sessão"), autentica com a conta recém-criada
    botoes_login = driver.find_elements(
        By.XPATH,
        "//button[contains(translate(normalize-space(.), 'INICIARSESSÃOÇÃ', 'iniciarsessaoca'), 'iniciar')]"
    )
    if botoes_login and botoes_login[0].is_displayed():
        campo_email_login = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "input[type='email'], input[name='email']"))
        )
        campo_email_login.clear()
        campo_email_login.send_keys(email)

        campo_senha_login = driver.find_element(By.CSS_SELECTOR, "input[type='password']")
        campo_senha_login.clear()
        campo_senha_login.send_keys(senha)

        botoes_login[0].click()

    # Aguarda entrar no painel administrativo
    wait.until(
        lambda d: "login" not in d.current_url.lower()
        and (
            len(d.find_elements(By.TAG_NAME, "table")) > 0
            or len(d.find_elements(By.XPATH, "//button[contains(., 'Novo') or contains(., 'Cadastrar') or contains(., 'Adicionar')]")) > 0
            or len(d.find_elements(By.TAG_NAME, "nav")) > 0
        )
    )
    return email, senha


def executar_ct(driver: webdriver.Chrome, wait: WebDriverWait, row: pd.Series) -> dict:
    try:
        btn_novo = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button[contains(., 'Novo') or contains(., 'Cadastrar') or contains(., 'Adicionar')]"
            ))
        )
        btn_novo.click()

        wait.until(EC.visibility_of_element_located((By.NAME, "name"))).send_keys(str(row["nome"]))

        for campo, valor in [("price", row["preco"]), ("stock", row["estoque"])]:
            el = driver.find_elements(By.NAME, campo)
            if el:
                el[0].clear()
                el[0].send_keys(str(valor))

        driver.find_element(
            By.XPATH,
            "//button[@type='submit' or contains(., 'Salvar') or contains(., 'Criar')]"
        ).click()

        driver.refresh()
        corpo = wait.until(EC.presence_of_element_located((By.TAG_NAME, "body"))).text
        encontrado = str(row["nome"]) in corpo
        status = "PASSOU" if encontrado == bool(row["esperado_na_listagem"]) else "FALHOU"
    except Exception as e:
        status = f"ERRO ({type(e).__name__})"

    evidencia = f"evidencias/{row['ct']}.png"
    driver.save_screenshot(evidencia)

    return {
        "ct": row["ct"],
        "produto": row["nome"],
        "status": status,
        "evidencia": evidencia,
    }


def clicar_seguro(driver: webdriver.Chrome, wait: WebDriverWait, locator: tuple) -> None:
    elemento = wait.until(EC.element_to_be_clickable(locator))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
    respirar(0.5, "Aguardando estabilidade antes do clique")
    try:
        elemento.click()
    except Exception:
        driver.execute_script("arguments[0].click();", elemento)


def preencher_seguro(driver: webdriver.Chrome, wait: WebDriverWait, locator: tuple, valor: str) -> None:
    campo = wait.until(EC.visibility_of_element_located(locator))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", campo)
    respirar(0.4, "Posicionado no campo")
    try:
        campo.clear()
        campo.send_keys(valor)
    except Exception:
        driver.execute_script(
            "arguments[0].focus(); arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('input', {bubbles: true}));",
            campo,
            valor,
        )

PAUSA_PADRAO = 1.5


def respirar(segundos: float = PAUSA_PADRAO, mensagem: str = "") -> None:
    if mensagem:
        print(f"  -> {mensagem} ({segundos:.1f}s)")
    time.sleep(segundos)


def executar_ct(driver: webdriver.Chrome, wait: WebDriverWait, row: pd.Series) -> dict:
    print(f"\n--- Executando {row['ct']}: {row['nome']} ---")
    try:
        clicar_seguro(
            driver,
            wait,
            (By.XPATH, "//button[contains(., 'Novo') or contains(., 'Cadastrar') or contains(., 'Adicionar')]"),
        )
        respirar(1.5, "Formulário de produto aberto")

        preencher_seguro(driver, wait, (By.NAME, "name"), str(row["nome"]))
        respirar(0.8, "Nome preenchido")

        if driver.find_elements(By.NAME, "price"):
            preencher_seguro(driver, wait, (By.NAME, "price"), str(row["preco"]))
            respirar(0.8, "Campo 'price' preenchido")

        campos_estoque = driver.find_elements(
            By.CSS_SELECTOR,
            "input[name='stock'], input[name='quantity'], input[name='estoque'], input[type='number']"
        )
        if campos_estoque:
            try:
                preencher_seguro(
                    driver,
                    wait,
                    (By.CSS_SELECTOR, "input[name='stock'], input[name='quantity'], input[name='estoque']"),
                    str(row["estoque"]),
                )
                respirar(0.8, "Campo de estoque preenchido")
            except Exception as exc_estoque:
                print(f"  -> Aviso ao preencher estoque ({type(exc_estoque).__name__}), seguindo...")
                
        clicar_seguro(
            driver,
            wait,
            (By.XPATH, "//button[@type='submit' or contains(., 'Salvar') or contains(., 'Criar')]"),
        )
        respirar(2.0, "Aguardando envio do produto")

        driver.refresh()
        respirar(2.0, "Aguardando recarregamento da página (F5)")

        corpo = wait.until(EC.presence_of_element_located((By.TAG_NAME, "body"))).text
        encontrado = str(row["nome"]) in corpo
        status = "PASSOU" if encontrado == bool(row["esperado_na_listagem"]) else "FALHOU"
    except Exception as e:
        status = f"ERRO ({type(e).__name__})"

    evidencia = f"evidencias/{row['ct']}.png"
    driver.save_screenshot(evidencia)
    respirar(1.0, f"Evidência salva em {evidencia}")

    return {
        "ct": row["ct"],
        "produto": row["nome"],
        "status": status,
        "evidencia": evidencia,
    }


def main() -> None:
    df_testes = gerar_massa_ct04_ct05()
    driver = webdriver.Chrome()
    driver.maximize_window()
    wait = WebDriverWait(driver, 60)
    resultados = []

    try:
        email_criado, _ = criar_conta_e_entrar(driver, wait)
        print(f"Conta criada e autenticada: {email_criado}")

        for _, row in df_testes.iterrows():
            resultados.append(executar_ct(driver, wait, row))
    finally:
        driver.quit()

    df_res = pd.DataFrame(resultados)
    df_res.to_csv("resultado_ct04_ct05.csv", index=False, encoding="utf-8-sig")
    print("\n=== RESULTADO ===")
    print(df_res.to_string(index=False))


if __name__ == "__main__":
    main()