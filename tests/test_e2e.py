import json
import os
import shutil
import time
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait

from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.produto_page import ProdutoPage

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'evidencias' / ('e2e-' + time.strftime('%Y%m%d-%H%M%S') + '-' + uuid4().hex[:6])
REPORT = ROOT / 'relatorios' / (RUN.name + '.json')
API_HOST = 'apipf.jogajuntoinstituto.org'


class Network:
    def __init__(self, driver):
        self.driver = driver
        self.requests = {}
        self.responses = []

    def poll(self):
        for entry in self.driver.get_log('performance'):
            event = json.loads(entry['message'])['message']
            p = event.get('params', {})
            rid = p.get('requestId')
            if event['method'] == 'Network.requestWillBeSent':
                req = p['request']
                url = urlsplit(req['url'])
                if url.hostname == API_HOST and url.path in ('', '/'):
                    self.requests[rid] = req['method']
            elif event['method'] == 'Network.responseReceived' and rid in self.requests:
                self.responses.append({'method': self.requests[rid], 'http': int(p['response']['status'])})
        return self.responses

    def response(self, method, after=0, timeout=15):
        return WebDriverWait(self.driver, timeout).until(
            lambda _: next((r for r in self.poll()[after:] if r['method'] == method), False))


def main():
    RUN.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(exist_ok=True)
    email = os.environ.get('QA_EMAIL')
    if not email:
        raise RuntimeError('Defina QA_EMAIL para a conta QA existente')
    password = os.environ.get('QA_PASSWORD')
    if not password:
        from getpass import getpass
        password = getpass('Senha da conta QA existente: ')
    image = ROOT / 'fixtures/produto.png'
    if not image.is_file():
        raise RuntimeError('Fixture fixtures/produto.png ausente')
    options = Options()
    browser = shutil.which('chromium-browser') or shutil.which('chromium') or shutil.which('google-chrome')
    if browser:
        options.binary_location = browser
    options.add_argument('--window-size=1440,1000')
    options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
    driver = webdriver.Chrome(service=Service(shutil.which('chromedriver')), options=options)
    wait = WebDriverWait(driver, 15)
    network = Network(driver)
    results = []

    def record(case, status, detail, screenshot=True):
        evidence = None
        if screenshot:
            # Screenshots only, never export headers, payloads or tokens.
            file = RUN / (case + '.png')
            if driver.save_screenshot(str(file)):
                evidence = str(file.relative_to(ROOT))
        results.append({'caso': case, 'status': status, 'detalhe': detail, 'evidencia': evidence})
        print(f'{case}: {status} - {detail}', flush=True)
        REPORT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')

    def pending(case, reason):
        record(case, 'BLOCKED', reason, False)

    try:
        try:
            LoginPage(driver, wait).login(email, password)
            record('E2E-LOGIN', 'PASS', 'Painel administrativo exibido após login')
        except TimeoutException:
            record('E2E-LOGIN', 'INCONCLUSIVO', 'Tempo excedido; verificar seletores e estado da tela', False)
            for case in ['E2E-LISTAGEM','E2E-CADASTRO','E2E-PRECO-NEGATIVO','E2E-BUSCA','E2E-EDICAO','E2E-EXCLUSAO']:
                pending(case, 'Pré-condição de login não confirmada')
            return 1
        try:
            listing = network.response('GET')
            http = listing['http']
            record('E2E-LISTAGEM', 'FAIL' if http >= 400 else 'INCONCLUSIVO',
                   f'GET / HTTP {http}; sucesso HTTP isolado não comprova renderização')
        except TimeoutException:
            http = None
            record('E2E-LISTAGEM', 'INCONCLUSIVO', 'Resposta da listagem não capturada')
        for case, price in [('E2E-CADASTRO','99.90'), ('E2E-PRECO-NEGATIVO','-50.00')]:
            try:
                start = len(network.poll())
                DashboardPage(driver, wait).open_product_form()
                form = ProdutoPage(driver, wait)
                form.fill('QA E2E ' + uuid4().hex[:10], price, image)
                form.submit()
                try:
                    response = network.response('POST', start)
                    code = response['http']
                    if code >= 400:
                        try:
                            WebDriverWait(driver, 3).until(lambda _: form.error_visible())
                        except TimeoutException:
                            pass
                    if case == 'E2E-CADASTRO':
                        status = 'FAIL' if code >= 400 else 'INCONCLUSIVO'
                    else:
                        status = 'BLOCKED' if code in (401,403) else 'FAIL' if code >= 500 else 'INCONCLUSIVO'
                    record(case, status, f'POST / HTTP {code}; toast de erro: {form.error_visible()}; persistência não verificada')
                except TimeoutException:
                    record(case, 'INCONCLUSIVO', 'POST não capturado; possível validação local ou seletor')
            except (TimeoutException, RuntimeError) as exc:
                record(case, 'INCONCLUSIVO', 'Falha de interação da automação: ' + type(exc).__name__)
            driver.refresh()
        for case in ['E2E-BUSCA', 'E2E-EDICAO', 'E2E-EXCLUSAO']:
            if http in (401,403):
                pending(case, 'Listagem autenticada rejeitada; registros indisponíveis para interação')
            else:
                record(case, 'NAO_EXECUTADO', 'Seletores e pré-condições ainda não validados', False)
        return 1 if any(r['status'] != 'PASS' for r in results) else 0
    finally:
        driver.quit()
        print('Relatório:', REPORT)
        print('Evidências:', RUN)


if __name__ == '__main__':
    raise SystemExit(main())
