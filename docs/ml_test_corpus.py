"""
Размеченный вручную тестовый корпус для замера точности ML на русском.
20 фраз: 7 positive, 7 negative, 6 neutral — реалистичные дневниковые записи.
"""
import json
import time
import urllib.request

API = "http://127.0.0.1:8000"

# (текст, ожидаемый_label, tag) — ground truth размечена вручную
CORPUS = [
    # positive (7)
    ("Сегодня закрыл лабу по матану, чувствую себя горой!", "positive", "учёба"),
    ("Отличная тренировка, новый рекорд в жиме лёжа", "positive", "спорт"),
    ("Встретился с друзьями после долгого перерыва, было очень тепло", "positive", "друзья"),
    ("Защитил курсовую на отлично, наконец-то выдохнул", "positive", "учёба"),
    ("Пробежал десятку впервые в жизни, ноги болят но я счастлив", "positive", "спорт"),
    ("Купил себе новую механическую клавиатуру, кайфую от звука", "positive", "хобби"),
    ("Сходил с девушкой в кино, отличный вечер", "positive", "семья"),

    # negative (7)
    ("На работе аврал, начальник наорал, чувствую полное выгорание", "negative", "работа"),
    ("Завалил экзамен по статистике, теперь пересдача", "negative", "учёба"),
    ("Поссорился с родителями из-за денег, настроение ниже плинтуса", "negative", "семья"),
    ("Третий день не могу нормально спать, голова раскалывается", "negative", "сон"),
    ("Опять переработка до ночи, никакой жизни вне работы", "negative", "работа"),
    ("Простыл, лежу с температурой, всё валится из рук", "negative", None),
    ("Дедлайн горит, ничего не успеваю, паника", "negative", "учёба"),

    # neutral (6)
    ("Обычный день, утром кофе, потом пары, вечером сериал", "neutral", "учёба"),
    ("Сделал домашку по англу, ничего особенного", "neutral", "учёба"),
    ("Сходил в магазин за продуктами на неделю", "neutral", None),
    ("Прочитал главу из книги перед сном", "neutral", "хобби"),
    ("Поработал над пет-проектом часа два, продвинулся", "neutral", "хобби"),
    ("Позвонил маме, поговорили минут двадцать", "neutral", "семья"),
]


def main():
    results = []
    correct = 0
    timings = []

    print(f"Тестируем {len(CORPUS)} размеченных записей...\n")

    for i, (text, expected, tag) in enumerate(CORPUS, 1):
        body = json.dumps({"text": text, "tag": tag}).encode("utf-8")
        req = urllib.request.Request(
            API + "/entries",
            data=body,
            headers={"content-type": "application/json"},
            method="POST",
        )
        t0 = time.perf_counter()
        with urllib.request.urlopen(req) as r:
            resp = json.loads(r.read())
        dt_ms = (time.perf_counter() - t0) * 1000
        timings.append(dt_ms)

        predicted = resp["sentiment_label"]
        score = resp["sentiment_score"]
        ok = predicted == expected
        if ok:
            correct += 1

        mark = "✓" if ok else "✗"
        print(f"{i:2d}. {mark} expect={expected:8s} got={predicted:8s} "
              f"score={score:+.2f} t={dt_ms:5.0f}ms | {text[:60]}")
        results.append({
            "text": text,
            "expected": expected,
            "predicted": predicted,
            "score": score,
            "correct": ok,
            "tag": tag,
            "latency_ms": round(dt_ms, 1),
        })

    n = len(CORPUS)
    acc = correct / n * 100
    avg_t = sum(timings) / len(timings)
    print(f"\n--- РЕЗУЛЬТАТ ---")
    print(f"Accuracy: {correct}/{n} = {acc:.1f}%")
    print(f"Среднее время отклика: {avg_t:.0f} ms")
    print(f"Минимум: {min(timings):.0f} ms, максимум: {max(timings):.0f} ms")

    # confusion matrix
    labels = ["positive", "neutral", "negative"]
    cm = {e: {p: 0 for p in labels} for e in labels}
    for r in results:
        cm[r["expected"]][r["predicted"]] += 1
    print(f"\nConfusion matrix (rows=expected, cols=predicted):")
    print(f"            {'  '.join(f'{l[:4]:>5s}' for l in labels)}")
    for e in labels:
        print(f"  {e[:4]:>4s}      {'  '.join(f'{cm[e][p]:>5d}' for p in labels)}")

    with open("/tmp/ml_test_results.json", "w") as f:
        json.dump({
            "n": n,
            "correct": correct,
            "accuracy": acc,
            "avg_latency_ms": round(avg_t, 1),
            "min_latency_ms": round(min(timings), 1),
            "max_latency_ms": round(max(timings), 1),
            "confusion_matrix": cm,
            "results": results,
        }, f, ensure_ascii=False, indent=2)
    print("\nДетали сохранены в /tmp/ml_test_results.json")


if __name__ == "__main__":
    main()
