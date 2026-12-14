import time
import random
from datetime import datetime
from playwright.sync_api import sync_playwright

# Список всех разделов-товаров
TRADE_URLS = [
    "https://funpay.com/",
]


def format_hm(seconds):
    total_minutes = round(seconds / 60)
    hours = total_minutes // 60
    minutes = total_minutes % 60
    if hours > 0:
        return f"{hours} ч. {minutes} мин."
    return f"{minutes} мин."


def wait_with_notifications(total_seconds):
    finish_time = datetime.now().strftime("%H:%M:%S")
    print(f"💤 [{finish_time}] Цикл завершен! Следующий запуск через {format_hm(total_seconds)}.")

    remaining = total_seconds

    # Первые 3 часа: пишем раз в час
    for _ in range(3):
        if remaining <= 3600:
            break
        time.sleep(3600)
        remaining -= 3600
        now = datetime.now().strftime("%H:%M:%S")
        print(f"⏳ [{now}] До следующего цикла осталось {format_hm(remaining)}.")

    # В последний час: ждем до отметки 5 минут (300 сек) до старта
    if remaining > 300:
        time.sleep(remaining - 300)
        remaining = 300
        now = datetime.now().strftime("%H:%M:%S")
        print(f"⚠️ [{now}] Внимание! До запуска нового цикла осталось 5 мин.")

    # Дожидаемся оставшиеся 5 минут
    if remaining > 0:
        time.sleep(remaining)


def bump_offers():
    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
        except Exception:
            print("❌ Не удалось подключиться к браузеру. Убедитесь, что открыто окно Chrome с портом 9222.")
            return

        page = context.new_page()

        # Перемешиваем ссылки при каждом проходе
        urls = list(dict.fromkeys(TRADE_URLS))
        random.shuffle(urls)

        for index, link in enumerate(urls, start=1):
            try:
                page.goto(link)
                page.wait_for_load_state("domcontentloaded")
                time.sleep(random.uniform(1.0, 1.8))

                bump_btn = page.locator("button:has-text('Поднять предложения')").first

                if bump_btn.is_visible() and bump_btn.is_enabled():
                    bump_btn.click()
                    time.sleep(random.uniform(1.0, 1.5))

                    # Проверяем появление окна "Выбор категорий"
                    modal = page.locator(".modal-content:has-text('Выбор категорий')")

                    if modal.is_visible():
                        labels = modal.locator("label")
                        count = labels.count()

                        for i in range(count):
                            lbl = labels.nth(i)
                            cb = lbl.locator("input[type='checkbox']")
                            if cb.count() > 0 and cb.is_enabled() and not cb.is_checked():
                                lbl.click()
                                time.sleep(random.uniform(0.2, 0.5))

                        confirm_btn = modal.locator("button:has-text('Поднять предложения')")
                        if confirm_btn.is_visible() and confirm_btn.is_enabled():
                            confirm_btn.click()
                            print(f"[{index}/{len(urls)}] ✅ Поднято (с выбором категорий): {link}")
                            time.sleep(random.uniform(1.5, 2.5))
                    else:
                        print(f"[{index}/{len(urls)}] ✅ Поднято (в 1 клик): {link}")
                        time.sleep(random.uniform(1.5, 2.5))

                    # Пауза побольше после реального поднятия
                    time.sleep(random.uniform(2.0, 3.5))
                else:
                    print(f"[{index}/{len(urls)}] ⏳ Пропуск (еще рано): {link}")
                    # Короткая пауза при пропуске
                    time.sleep(random.uniform(1.0, 2.0))

            except Exception as e:
                print(f"[{index}/{len(urls)}] ⚠️ Ошибка на {link}: {e}")
                time.sleep(1.5)

        page.close()


if __name__ == "__main__":
    while True:
        now = datetime.now().strftime("%H:%M:%S")
        print(f"\n🚀 [{now}] Запуск цикла поднятия ({len(TRADE_URLS)} разделов)...")
        bump_offers()

        # Ждем 4 часа (14400 сек) + случайный разброс 2–8 минут
        sleep_seconds = 14400 + random.randint(120, 480)
        wait_with_notifications(sleep_seconds)