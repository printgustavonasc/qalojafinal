
from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class ProdutoPage:
    def __init__(self, driver, wait):
        self.driver = driver
        self.wait = wait

    def fill(self, name, price, image):
        campos = [
            ("name", name),
            ("description", "Produto de teste E2E"),
            ("price", price),
            ("shipment", "15.00")
        ]

        for key, value in campos:
            print(f"Preenchendo: {key}", flush=True)

            field = self.wait.until(
                EC.visibility_of_element_located(
                    (By.NAME, key)
                )
            )

            field.clear()
            field.send_keys(value)

        print("Selecionando categoria Roupas...", flush=True)

        xpath = (
            "//*[translate(normalize-space(text()), "
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', "
            "'abcdefghijklmnopqrstuvwxyz')='roupas']"
        )

        categoria = self.wait.until(
            lambda d: next(
                (e for e in d.find_elements(By.XPATH, xpath)
                 if e.is_displayed() and e.is_enabled()
                 and e.tag_name != "a"),
                False
            )
        )

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            categoria
        )

        categoria.click()

        print("Anexando imagem...", flush=True)

        arquivo = self.wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, 'input[type="file"]')
            )
        )

        arquivo.send_keys(str(Path(image).resolve()))

        print("Imagem anexada.", flush=True)

    def submit(self):
        print("Enviando formulário...", flush=True)

        name = self.wait.until(
            EC.visibility_of_element_located(
                (By.NAME, "name")
            )
        )

        form = name.find_element(
            By.XPATH, "./ancestor::form[1]"
        )

        buttons = [
            b for b in form.find_elements(
                By.CSS_SELECTOR, 'button[type="submit"]'
            )
            if b.is_displayed()
        ]

        if len(buttons) != 1:
            raise RuntimeError(
                "Botão de envio não identificado."
            )

        self.wait.until(
            EC.element_to_be_clickable(buttons[0])
        ).click()

    def error_visible(self):
        return any(
            e.is_displayed()
            for e in self.driver.find_elements(
                By.XPATH,
                '//*[normalize-space(text())="Erro ao enviar o produto!"]'
            )
        )
