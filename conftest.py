import sys
from typing import Generator
import pytest
import allure
from selenium import webdriver
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import BASE_URL, AUTH_START_URL


@pytest.fixture(scope="session")
def driver_session() -> Generator[WebDriver, None, None]:
    """Инициализация браузера на весь период сессии тестов (Один запуск)."""
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    driver: WebDriver = webdriver.Chrome(options=options)
    driver.maximize_window()

    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": (
            "Object.defineProperty(navigator, 'webdriver', "
            "{get: () => undefined})")}
            )
    yield driver
    driver.quit()


@pytest.fixture(scope="session")
def authorized_driver(driver_session: WebDriver) -> WebDriver:
    """Фикстура сквозной UI-авторизации: автоматический клик 'Ещё'
    + ожидание ручного ввода логина."""
    driver = driver_session
    wait: WebDriverWait = WebDriverWait(driver, 15)

    with allure.step(
            f"Открыть стартовую страницу Кинопоиска "
            f"для авторизации: {AUTH_START_URL}"):

        driver.get(AUTH_START_URL)

    with allure.step(
            "АВТОМАТИЧЕСКИ: Нажать на UI-кнопку 'Войти' для вызова формы"):
        login_btn = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//button[contains(., 'Войти')] | "
                    "//a[contains(., 'Войти')] | "
                    "//button[@data-testid='loginHeaderButton']"))
        )

        driver.execute_script("arguments[0].click();", login_btn)

    with allure.step("АВТОМАТИЧЕСКИ: Нажать кнопку 'Ещё' на форме Яндекса"):
        try:
            more_btn = wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, "//button[contains(., 'Ещё')] | "
                        "//span[contains(., 'Ещё')]/ancestor::button | "
                        "//button[@data-t='button:pseudo']"))
            )

            driver.execute_script("arguments[0].click();", more_btn)
        except Exception:
            pass

    # 🛑 СТРОГО СОХРАНЕНО: Полуавтоматический шаг ожидания ваших ручных
    # действий (НЕ МЕНЯЕТСЯ)
    with allure.step(
            "ПОЛУАВТОМАТИЧЕСКИЙ РЕЖИМ (ОДИН РАЗ ЗА СЕССИЮ): "
            "Ожидание авторизации и выбора профиля"):
        print("\n" + "="*80)
        print(
            "⚠️ [QA АВТОМАТИЗАЦИЯ]: КНОПКА 'ЕЩЁ' НАЖАТА АВТОМАТИЧЕСКИ! "
            "ТЕСТ НА ПАУЗЕ!")
        print(
            "➡️ 1. Кликните мышкой на пункт 'Войти по логину' "
            "в открывшемся меню.")
        print(
            "➡️ 2. Введите вашу почту *** и пароль *** РУКАМИ.")
        print("➡️ 3. Нажмите кнопку войти на форме.")
        print(
            "➡️ 4. КРИТИЧЕСКИ ВАЖНО: На форме Кинопоиска 'Кто смотрит?' "
            "нажмите на ВЗРОСЛЫЙ профиль!")
        print(
            "➡️ Как только откроется сам кинотеатр, "
            "автоматические тесты начнутся сами!")
        print("="*80 + "\n")
        sys.stdout.flush()

        # Динамически выжидаем до 90 секунд,
        # пока со страницы ПОЛНОСТЬЮ не исчезнут
        # любые текстовые упоминания окон выбора профилей и страниц паспорта
        sms_wait = WebDriverWait(driver, 90)
        sms_wait.until(EC.none_of(
            EC.url_contains("passport.yandex"),
            EC.url_contains("profiles"),
            EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(), 'Кто смотрит') "
                    "or contains(text(), 'Профиль')]"))
        ))

    with allure.step(
        "Перенаправить контекст выполнения на целевой "
            "поддомен онлайн-кинотеатра"):
        driver.get(BASE_URL)
    wait.until(EC.url_contains(BASE_URL.replace("https://", "")))

    return driver


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Хук Pytest, который перехватывает результат
    выполнения каждого шага теста.
    Если тест падает (failed), автоматически делает скриншот и
    собирает логи браузера.
    """
    # Шаг 1. Перехватываем управление перед вынесением вердикта теста
    outcome = yield
    report = outcome.get_result()

    # Шаг 2. Если упала основная фаза вызова теста (call)
    if report.when == "call" and report.failed:
        # Проверяем, помечен ли тест маркером @pytest.mark.ui
        if "ui" in item.keywords:
            driver = None
            # Динамически вытягиваем активный браузер из запущенных фикстур
            # упавшего теста
            if "authorized_driver" in item.funcargs:
                driver = item.funcargs["authorized_driver"]
            elif "driver_session" in item.funcargs:
                driver = item.funcargs["driver_session"]

            if driver:
                # 1: Автоматический скриншот страницы в формате PNG
                try:
                    allure.attach(
                        driver.get_screenshot_as_png(),
                        name="Скриншот при падении теста",
                        attachment_type=allure.attachment_type.PNG
                    )
                except Exception as e:
                    print(
                        f"\n[QA ERROR] Не удалось "
                        f"сохранить скриншот для Allure: {e}")

                # 2: Сбор системных логов консоли (ошибки JS / сети)
                try:
                    browser_logs = driver.get_log("browser")
                    if browser_logs:
                        formatted_logs = "\n".join(
                            f"[{log['level']}] {log['timestamp']}: "
                            f"{log['message']}"
                            for log in browser_logs
                        )
                        allure.attach(
                            formatted_logs,
                            name="Логи консоли браузера (Console Logs)",
                            attachment_type=allure.attachment_type.TEXT
                        )
                except Exception as e:
                    print(
                        f"\n[QA ERROR] Не удалось собрать логи браузера "
                        f"для Allure: {e}")
