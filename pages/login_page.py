from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class LoginPage:
    URL = 'https://qalojafinal.jogajuntoinstituto.org'

    def __init__(self, driver, wait):
        self.driver, self.wait = driver, wait

    def login(self, email, password):
        self.driver.get(self.URL)
        for locator, value in [
            ((By.CSS_SELECTOR, 'input[placeholder="Digite seu e-mail"], input[type="email"]'), email),
            ((By.CSS_SELECTOR, 'input[type="password"]'), password),
        ]:
            field = self.wait.until(EC.visibility_of_element_located(locator))
            field.clear()
            field.send_keys(value)
        self.wait.until(EC.element_to_be_clickable((By.XPATH,
            '//button[contains(normalize-space(.), "Iniciar sessão")]'))).click()
        self.wait.until(EC.visibility_of_element_located((By.XPATH,
            '//h1[contains(normalize-space(.), "Backoffice JogaJunto")]')))
