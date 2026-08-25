from typing import Final
import allure
import pytest
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

from config import (BASE_URL,
                    TEST_MOVIE_UI_ID,
                    TEST_SERIES_UI_ID,
                    TEST_EPISODE_PARAMS)


# ---------------------------------------------------------------------------
# UI ТЕСТ 1: Добавление сериала в список «Буду смотреть» (Пункт 3)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Списки пользователей")
@allure.story("Добавление фильма в список 'Буду смотреть'")
def test_add_to_watchlist(authorized_driver: WebDriver) -> None:
    driver: WebDriver = authorized_driver
    wait: WebDriverWait = WebDriverWait(driver, 10)

    target_page: Final[str] = (
        f"{BASE_URL}/film/{TEST_MOVIE_UI_ID}/?socialAlias=MjM0OTIwNDg2")

    with allure.step(
            f"Перейти на страницу сериала в онлайн-кинотеатре: {target_page}"):
        driver.get(target_page)

    with allure.step("Нажать на кнопку-флажок 'Буду смотреть'"):
        # Находим саму иконку флажка
        flag_icon: WebElement = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//span[contains(@class, 'style_icon__jE_ef')]"))
        )

        # Считываем и сохраняем CSS-классы иконки ДО клика
        # (когда флажок пустой)
        initial_classes: str = flag_icon.get_attribute("class")

        # Находим родительскую кнопку для выполнения клика
        watch_later_btn: WebElement = flag_icon.find_element(
            By.XPATH, "./ancestor::button")

        # Выполняем нативный клик через JavaScript,
        # обходя любые перекрытия меню
        driver.execute_script("arguments[0].click();", watch_later_btn)

    with allure.step(
        "Проверить, что цвет флажка изменился"
            "(проверка смены CSS-класса)"):
        # Используем умное явное ожидание,
        # пока атрибут 'class' у иконки флажка не изменится
        wait.until(
            lambda d: flag_icon.get_attribute("class") != initial_classes)

        # Фиксируем новое состояние для Allure-отчета
        updated_classes: str = flag_icon.get_attribute("class")

        # Финальное утверждение (Assertion): проверяем,
        # что класс действительно обновился
        assert initial_classes != updated_classes, (
            f"Цвет флажка не изменился. "
            f"Класс до клика: '{initial_classes}', "
            f"класс после клика: '{updated_classes}'")


# ---------------------------------------------------------------------------
# UI ТЕСТ 2: Выставление числовой оценки сериалу (Пункт 5)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Рейтинги и оценки")
@allure.story("Выставление числовой оценки сериалу на странице контента")
def test_rate_movie(authorized_driver: WebDriver) -> None:
    driver: WebDriver = authorized_driver
    wait: WebDriverWait = WebDriverWait(driver, 12)
    actions = ActionChains(driver)

    target_page: Final[str] = (
        f"{BASE_URL}/film/{TEST_MOVIE_UI_ID}/?socialAlias=MjM0OTIwNDg2")

    with allure.step(
            f"Перейти на страницу сериала в онлайн-кинотеатре: {target_page}"):
        driver.get(target_page)

    with allure.step(
            "ПРЕДУСЛОВИЕ: Проверить и сбросить существующую оценку, "
            "если она была выставлена ранее"):
        try:
            # Даем 3 секунды, чтобы проверить, стоит ли уже какая-то оценка
            # (зеленый чипс/кнопка с числом)
            quick_wait = WebDriverWait(driver, 3)
            current_rating_chip = quick_wait.until(
                EC.presence_of_element_located((
                    By.XPATH, "//*[contains(@class, 'valuePositive') "
                    "or contains(@class, 'userRating') "
                    "or contains(@class, 'Vote')] | "
                    "//div[@data-tid]//*[text()='7']"
                ))
            )

            if current_rating_chip.is_displayed():
                with allure.step(
                        "Старая оценка обнаружена. Вызываем меню удаления"):
                    # Кликаем по кнопке с текущей оценкой,
                    # чтобы раскрыть контекстное меню Яндекса
                    driver.execute_script(
                        "arguments[0].click();", current_rating_chip)

                    # Находим кнопку «Удалить оценку»
                    delete_rating_btn = quick_wait.until(
                        EC.element_to_be_clickable(
                            (By.XPATH,
                                "//span[@data-testid="
                                "'kp-ui-kit.MenuItem.text' "
                                "and text()='Удалить оценку']"))
                    )
                    # Нажимаем «Удалить оценку» через JavaScript
                    driver.execute_script("arguments[0].click();",
                                          delete_rating_btn)

                    # Ждем, пока плашка со старой оценкой полностью исчезнет,
                    # подтверждая сброс
                    wait.until(EC.invisibility_of_element_located(
                        (By.XPATH, "//*[contains(@class, 'valuePositive') "
                            "or contains(@class, 'userRating')]"))
                            )
                    print(
                        "\n✅ [QA АВТОМАТИЗАЦИЯ]: "
                        "Предыдущая оценка успешно удалена "
                        "с сервера Кинопоиска.")
        except Exception:
            # Если плашка с оценкой изначально отсутствовала,
            # блок try безопасно пропустится
            print(
                "\n✅ [QA АВТОМАТИЗАЦИЯ]: "
                "Предыдущая оценка не найдена, страница чистая.")

    with allure.step(
            "Навести курсор на блок выставления оценки для раскрытия панели"):
        rating_block: WebElement = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(), 'Оценить')]/ancestor::div | "
                    "//div[contains(@class, 'rating') "
                    "or contains(@class, 'Vote')]"))
        )
        actions.move_to_element(rating_block).perform()

    with allure.step("Выставить оценку '7' (нажать на кнопку с цифрой 7)"):
        digit_seven_btn: WebElement = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[text()='7' or .= '7'] | "
                    "//div[contains(@class, 'vote')]//span[text()='7']"))
        )
        driver.execute_script("arguments[0].click();", digit_seven_btn)

    with allure.step("Проверить, что оценка успешно зафиксировалась"):
        user_rating_chip = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//*[contains(@class, 'valuePositive') "
                    "or contains(@class, 'userRating') "
                    "or contains(@class, 'Vote')]//"
                    "button[text()='7' or .='7'] | "
                    "//div[@data-tid]//*[text()='7']"))
        )
        assert user_rating_chip.is_displayed(), (
            "Выставленная оценка '7' не отобразилась на интерфейсе!")


# ---------------------------------------------------------------------------
# UI ТЕСТ 3: Поиск актера через выпадающий список поисковых подсказок (Пункт 8)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Каталог и поиск")
@allure.story("Поиск актера по имени и выбор из выпадающего списка подсказок")
def test_search_actor_by_name(authorized_driver: WebDriver) -> None:
    driver: WebDriver = authorized_driver
    wait: WebDriverWait = WebDriverWait(driver, 10)
    target_page: Final[str] = BASE_URL

    with allure.step(
            f"Открыть главную страницу онлайн-кинотеатра: {target_page}"):
        driver.get(target_page)

    with allure.step("Ввести имя актера в активное поле ввода в шапке сайта"):
        # Скрипт находит строку поиска по ее тегам
        search_input: WebElement = wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, "input[placeholder*='Фильмы'], "
                    "input[name='kp_query'], input[data-tid='search-input'], "
                    "input[type='search']"))
        )
        # Активируем фокус, очищаем поле и печатаем имя актера
        search_input.click()
        search_input.clear()
        search_input.send_keys("Киану Ривз")

    with allure.step(
            "Из динамического выпадающего списка поисковых подсказок "
            "выбрать актера 'Киану Ривз'"):
        # Ожидаем появление всплывающего блока подсказок
        # Яндекса/Кинопоиска под полем ввода
        suggested_actor_link: WebElement = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//*[contains(text(), 'Киану Ривз')]"))
        )
        # Нажимаем на подсказку строго через JavaScript,
        # чтобы обойти риски мгновенного закрытия попапа
        driver.execute_script("arguments[0].click();", suggested_actor_link)

    with allure.step(
            "Проверить, что после клика по подсказке "
            "страница с информацией об актере успешно открылась"):
        # Валидируем появление имени Киану Ривза
        # в главном заголовке открывшейся страницы
        actor_name_header: WebElement = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//h1 | //*[contains(@class, 'title') "
                    "and contains(text(), 'Киану Ривз')]"))
        )
        assert "Киану Ривз" in actor_name_header.text, (
            f"Ожидалась страница Киану Ривза, "
            f"но открылся заголовок: '{actor_name_header.text}'"
        )


# ---------------------------------------------------------------------------
# UI ТЕСТ 4: Работа фильтров в каталоге по жанрам (Пункт 7)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Каталог и фильтры")
@allure.story("Фильтрация контента в каталоге по жанру 'Комедии'")
def test_filter_by_genre(authorized_driver: WebDriver) -> None:
    driver: WebDriver = authorized_driver
    wait: WebDriverWait = WebDriverWait(driver, 10)
    target_page: Final[str] = BASE_URL

    with allure.step(
            f"Открыть главную страницу онлайн-кинотеатра: {target_page}"):
        driver.get(target_page)

    with allure.step("В развернувшемся списке выбрать слово 'Фильмы'"):
        # Динамически ждем готовности элемента к клику
        movies_section_link: WebElement = wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "a[href*='/lists/categories/movies/']"))
        )
        driver.execute_script("arguments[0].click();", movies_section_link)

    with allure.step(
            "Нажать на появившийся пункт 'Жанры' для раскрытия списка"):
        # Динамически ожидаем появление и кликабельность строки "Жанры"
        # после выбора 'Фильмы'
        genres_accordion_toggle: WebElement = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//a[text()='Жанры']"))
        )
        driver.execute_script("arguments[0].click();", genres_accordion_toggle)

    with allure.step("Из раскрывшегося списка жанров выбрать 'Комедии'"):
        # Тест сам дождется окончания анимации развертывания меню
        # и мгновенно кликнет по "Комедии'
        comedy_option: WebElement = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//*[text()='Комедии']"))
        )
        driver.execute_script("arguments[0].click();", comedy_option)

    with allure.step(
            "Проверить отображение активного UI тега "
            "выбранного жанра 'Комедии'"):
        # 1. Ожидаем появление главного заголовка страницы,
        # содержащий текст "Комедии"
        active_genre_tag: WebElement = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//span[contains(@class, 'selectedItem') "
                    "and text()='Комедии']"))
        )
        assert active_genre_tag.is_displayed()
        "Активный тег жанра'Комедии' не отображается в фильтре!"


# ---------------------------------------------------------------------------
# UI ТЕСТ 5: Работа кнопки «Пропустить заставку» в плеере сериала (Пункт 14)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Видеоплеер")
@allure.story("Запуск видеопотока и нажатие кнопки пропуска интро")
def test_skip_intro(authorized_driver: WebDriver) -> None:
    driver: WebDriver = authorized_driver
    wait: WebDriverWait = WebDriverWait(driver, 10)

    # Ссылка собирается корректно на основе хоста и параметров эпизода из .env
    target_page: Final[str] = (
        f"{BASE_URL}/series/{TEST_SERIES_UI_ID}/?{TEST_EPISODE_PARAMS}")

    with allure.step(f"Открыть страницу сериала: {target_page}"):
        driver.get(target_page)

    with allure.step(
            "Нажать на оранжевую кнопку запуска плеера "
            "('Продолжить просмотр' / 'Смотреть')"):
        play_btn: WebElement = wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "a[data-test-id='Watch'], "
                    "button[data-test-id='Watch']"))
        )
        driver.execute_script("arguments[0].click();", play_btn)

    with allure.step(
            "Дождаться инициализации медиапотока и "
            "начала воспроизведения серии"):
        # Увеличиваем таймаут до 35 секунд специально
        # для тяжелого видеоплеера Кинопоиска.
        video_wait = WebDriverWait(driver, 35)
        video_element: WebElement = video_wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "div[class*='interactiveBlock']"))
        )
        assert video_element.is_displayed(), (
            "Интерактивный блок плеера не отрисовался на UI страницы")

    with allure.step(
            "Ожидать автоматического появления интерактивной кнопки "
            "'Пропустить' и нажать ее"):
        # Кнопка появляется сразу, даем динамический запас времени до 45 секунд
        player_wait = WebDriverWait(driver, 45)

        # Сохраняем ваш точный работающий селектор группы кнопок Яндекса
        skip_btn: WebElement = player_wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR,
                 "[data-tid='SkipButtonGroup'] button[class*='orange']"))
        )

        #  эмуляция человеческого нажатия для срабатывания React-событий
        try:
            # Шаг 1: Физически перемещаем курсор мыши OS на кнопку и совершаем
            # нативный аппаратный клик
            ActionChains(driver).move_to_element(skip_btn).click().perform()
        except Exception:
            try:
                # Шаг 2: Резервный слой — стандартный клик через API WebDriver
                # (имитирует нажатие клавиши)
                skip_btn.click()
            except Exception:
                # Шаг 3: Экстремальный JS-клик
                # на случай полной блокировки интерфейса слоями
                driver.execute_script("arguments[0].click();", skip_btn)

    with allure.step(
            "Проверить, что заставка успешно пропущена и кнопка исчезла"):
        # Дожидаемся полного исчезновения компонента с экрана,
        # подтверждая успешный пропуск интро
        wait.until(EC.invisibility_of_element(skip_btn))
