import re
from typing import List, Tuple, Dict, Optional, Set


# TYPY + PARSER + UNIFIKÁCIA + BACKWARD CHAINING

Term = Tuple[str, Tuple[str, ...]]
Rule = Tuple[Term, List[Term]]
Substitution = Dict[str, str]

atom_re = re.compile(r"\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\((.*?)\)\s*\.?$")
#перетворювати текст правил на структури

def parse_atom(s: str) -> Term:
    s = s.strip().rstrip('.')
    m = atom_re.match(s)#шукає співпадіння з шаблоном.
    if not m:
        name = s.strip()
        return (name, ()) if name else ("", ())#Якщо немає — повертає просте ім'я як Term.
    pred = m.group(1)#предікат
    args_str = m.group(2)
    if not args_str.strip():
        return (pred, ())
    args = tuple(a.strip() for a in args_str.split(','))
    return (pred, args)

def parse_rule(line: str) -> Rule:
    line = line.strip().rstrip('.')
    if ':-' in line:
        head_str, body_str = line.split(':-', 1)
        head = parse_atom(head_str)
        body = [parse_atom(a.strip()) for a in body_str.split(',') if a.strip()]
        return head, body
    else:
        return parse_atom(line), []

KB_RAW = [
    "burger(bigmac).", "burger(cheeseburger).", "burger(mcchicken).", "burger(spicychicken).",
    "drink(cola).", "drink(sprite).", "drink(juice).", "drink(coffee).",
    "sauce(ketchup).", "sauce(bbq).", "sauce(mayo).",
    "side(fries).",
    "combo(B, D, S) :- burger(B), drink(D), sauce(S).",
    "happy_meal(B) :- burger(B), drink(juice), side(fries).",
    "spicy_combo :- burger(spicychicken), sauce(bbq).",
    "vegetarian_drink(sprite).",      # ← тепер так
    "vegetarian_drink(juice).",      # ← так
    "vegetarian_drink(coffee).",     # ← і так
]

KNOWLEDGE_BASE: List[Rule] = [parse_rule(line) for line in KB_RAW]

def unify(x: str, y: str, theta: Substitution) -> Optional[Substitution]:
    if theta is None: return None
    if x == y: return theta
    if x.isupper() and x.isalpha(): return unify_var(x, y, theta)
    if y.isupper() and y.isalpha(): return unify_var(y, x, theta)
    return None if x != y else theta
#базова: якщо одна змінна (isupper()), йде в unify_var; якщо константи — порівнює.

def unify_var(var: str, val: str, theta: Substitution) -> Optional[Substitution]:
    if var in theta: return unify(theta[var], val, theta)
    if val in theta: return unify(var, theta[val], theta)
    new_theta = theta.copy()
    new_theta[var] = val
    return new_theta
#зв’язує змінну з значенням, перевіряє конфлікти.

def unify_terms(t1: Term, t2: Term, theta: Substitution) -> Optional[Substitution]:
    if theta is None:
        return None
    if t1[0] != t2[0] or len(t1[1]) != len(t2[1]):   
        return None
    for a1, a2 in zip(t1[1], t2[1]):
        theta = unify(a1, a2, theta)
        if theta is None:
            return None
    return theta
#уніфікує цілі терми: порівнює предикати, довжини аргументів, потім поаргументно уніфікує.

def prove(goal: Term, theta: Substitution, visited: Set[str]) -> List[Substitution]:
    key = f"{goal[0]}({','.join(goal[1])})"
    if key in visited: return [] #захист від циклів
    visited.add(key)
    results = []
    for head, body in KNOWLEDGE_BASE:
        new_theta = unify_terms(head, goal, theta.copy())
        if new_theta is not None:
            if not body:
                results.append(new_theta)
            else:
                results.extend(solve_body(body, new_theta, visited.copy()))
    return results
#
#Для кожного правила: уніфікує голову з ціллю.
#Якщо факт (немає тіла) — додає рішення.
#Якщо правило — викликає solve_body для тіла

def solve_body(goals: List[Term], theta: Substitution, visited: Set[str]) -> List[Substitution]:
    if not goals: return [theta]
    first, rest = goals[0], goals[1:]
    solutions = []
    for t1 in prove(first, theta, visited):
        solutions.extend(solve_body(rest, t1, visited.copy()))
    return solutions
#Бере першу ціль, доводить її через prove, потім рекурсивно решту.

# HLAVNÉ MENU + CYKLUS

def main():
    print("=" * 70)
    print("   EXPERTNÝ SYSTÉM MCDONALD'S")
    print("   Spätné reťazenie pravidiel v inferenčnej sieti")
    print("   (Backward Chaining – odvádzanie záverov)")
    print("=" * 70)
    print()
    print("ČO MÔŽEŠ ZADAŤ (príklady):")
    print("   combo(bigmac, cola, ketchup)       → Áno")
    print("   combo(X, cola, ketchup)            → všetky možné burgre")
    print("   happy_meal(mcchicken)              → Áno")
    print("   spicy_combo                        → Áno")
    print("   vegetarian_drink(sprite)           → Áno")
    print("   vegetarian_drink(cola)             → Nie")
    print("-" * 70)

    while True:
        print("\n" + "═" * 70)
        print("1. Zadať logický dopyt")
        print("0. Koniec")
        print("═" * 70)
        choice = input("Vyber (1 / 0): ").strip()

        if choice == "0":
            print("\nĎakujeme za použitie systému! Dovidenia")
            break
        if choice != "1":
            print("Nesprávna voľba – zadaj 1 alebo 0")
            continue

        q = input("\nTvoj dopyt: ").strip()
        if not q or q.lower() in ["koniec", "exit", "0"]:
            print("Končím...")
            break

        try:
            goal = parse_atom(q)
            solutions = prove(goal, {}, set())

            if solutions:
                print(f"\nÁNO! Nájdených {len(solutions)} riešenie(í):")
                for i, sub in enumerate(solutions, 1):
                    if sub:
                        bindings = ", ".join(f"{k}={v}" for k, v in sub.items())
                        print(f"  {i}. {bindings}")
                    else:
                        print(f"  {i}. ÁNO")
            else:
                print("\nNIE, také niečo v ponuke nemáme.")
        except Exception as e:
            print(f"\nChyba v zápise: {e}")

    input("\n\nStlač Enter pre zatvorenie okna...")\

if __name__ == "__main__":
    main()