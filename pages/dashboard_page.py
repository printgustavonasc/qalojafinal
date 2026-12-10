from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class DashboardPage:
    def __init__(self, driver, wait):
        self.driver, self.wait = driver, wait

    def open_product_form(self):
        button = self.wait.until(EC.element_to_be_clickable((By.XPATH,
            '//button[contains(normalize-space(.), "Adicionar")]')))
        button.click()
        self.wait.until(EC.visibility_of_element_located((By.NAME, 'name')))
