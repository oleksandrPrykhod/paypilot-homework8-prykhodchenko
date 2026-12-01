"""calibrate_run.py: прогнати суддю N разів по ЗАПИСАНИХ відповідях і порахувати
самоузгодженість та узгодженість з інтервалом Вілсона.

Запуск у контейнері з кореня репозиторію (де лежать judge.py і sets/):
  docker compose run --rm --entrypoint python eval tools/calibrate_run.py l09_labels
  (JUDGE_MODEL у .env; необов'язково: RUNS=5, TEMP=0.7, GROUP_BY_DISPUTED=1)

Перевірка цитати (ДЗ8, за коментарем ментора): непорожня `quote`, якої дослівно
немає в `answer_under_test`, робить вердикт виклику BADQUOTE — він ніколи не збігається
з міткою, тобто рахується як промах. Порожня цитата валідна: PASS за запереченим
критерієм («does not…») спирається на відсутність, цитувати нічого.

Чому не runner.py: для assertion "judge" ранер судить свіжу відповідь агента на `input`
і бере лише останній з runs. Тут судиться саме `answer_under_test`.
"""
import hashlib, json, os, sys, time
from collections import Counter
from datetime import datetime, timezone
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from judge import judge  # noqa: E402


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h, h


def quote_valid(quote: str, answer: str) -> bool:
    """Порожня цитата валідна; непорожня — лише якщо дослівно є у відповіді."""
    return not quote or quote in answer


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "l09_labels"
    path = ROOT / "sets" / f"{name}.jsonl"
    runs = int(os.environ.get("RUNS", "5"))
    temp = float(os.environ["TEMP"]) if os.environ.get("TEMP") else None
    model = os.environ.get("JUDGE_MODEL", "")
    if not model or model == "not-used":
        sys.exit("JUDGE_MODEL не задано (див. .env)")
    if not path.exists():
        sys.exit(f"Немає sets/{name}.jsonl. Це ваш розмічений набір: скопіюйте "
                 f"sets/{name}.lab.jsonl у sets/{name}.jsonl і поставте label кожному кейсу "
                 f"(крок 3 лабораторної), тоді запускайте скрипт.")
    cases = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.startswith("//")]
    cases = [c for c in cases if c["additional_metadata"].get("assertion") == "judge"]
    missing = [c["id"] for c in cases if "label" not in c["additional_metadata"]]
    if missing:
        sys.exit(f"немає label (розмітьте набір до прогону судді): {missing}")

    rows = []
    n_calls = n_nonempty = n_bad = 0
    for c in cases:
        m = c["additional_metadata"]
        vs, quotes = [], []
        for _ in range(runs):
            r = judge(c["input"], c["answer_under_test"], m["rubric"], model, temp)
            n_calls += 1
            if r["quote"]:
                n_nonempty += 1
            if not quote_valid(r["quote"], c["answer_under_test"]):
                n_bad += 1
                print(f'  ! {c["id"]}: цитати немає у відповіді, {r["verdict"]} → BADQUOTE: {r["quote"][:80]!r}')
                r["verdict"] = "BADQUOTE"
            vs.append(r["verdict"]); quotes.append(r["quote"])
        major = Counter(vs).most_common(1)[0][0]
        rows.append({"id": c["id"], "label": m["label"], "disputed": bool(m.get("disputed")),
                     "verdicts": vs, "majority": major, "stable": len(set(vs)) == 1,
                     "agree": major == m["label"], "quote_sample": quotes[0]})
        print(f'{c["id"]:<8} мітка {m["label"]:<4} вердикти {"".join(v[0] for v in vs)}'
              f'  більшість {major:<4} {"збіг" if major == m["label"] else "РОЗБІГ"}'
              f'{"" if len(set(vs)) == 1 else "  (нестабільний)"}')

    n = len(rows)
    stable = sum(r["stable"] for r in rows)
    agree = sum(r["agree"] for r in rows)
    print(f"\nцитата: непорожніх {n_nonempty} з {n_calls}, з них не дослівно у відповіді "
          f"(BADQUOTE, рахується як промах) {n_bad}")
    print(f"самоузгодженість: {stable} з {n}")
    p, lo, hi, h = wilson(agree, n)
    print(f"узгодженість:     {agree} з {n} = {p:.2f}, 95 % інтервал {lo:.2f}–{hi:.2f}  →  ±{h:.2f}")
    groups = {}
    for r in rows:
        g = "спірні" if r["disputed"] else ("очевидні " + r["label"])
        groups.setdefault(g, [0, 0]); groups[g][1] += 1; groups[g][0] += r["agree"]
    for g, (k, t) in sorted(groups.items()):
        print(f"  {g:<16} збіглося {k} з {t}")

    out = {"set": name, "set_hash": hashlib.sha256(path.read_bytes()).hexdigest()[:12],
           "judge_model": model, "temperature": temp, "runs": runs,
           "ran_at": datetime.now(timezone.utc).isoformat(),
           "self_consistency": [stable, n], "agreement": [agree, n],
           "agreement_wilson": [round(lo, 3), round(hi, 3)],
           "quote_check": {"calls": n_calls, "nonempty": n_nonempty, "badquote": n_bad},
           "cases": rows}
    rep = ROOT / "reports"; rep.mkdir(exist_ok=True)
    f = rep / f"calibration-{name}-{time.strftime('%Y%m%dT%H%M%S')}.json"
    f.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("звіт:", f.relative_to(ROOT))


if __name__ == "__main__":
    main()