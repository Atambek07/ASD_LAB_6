#!/usr/bin/env bash
# Сборка всех программ с ASan/UBSan и прогон сценариев. Запуск: ./test.sh
set -u
cd "$(dirname "$0")"
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
fail=0

for f in Lab6_DoublyList SR1_SwapNeighbours SR2_SortList SR3_CircularList SR4_MergeLists; do
    g++ -std=c++14 -Wall -Wextra -pedantic -Wshadow -fsanitize=address,undefined \
        "$f.cpp" -o "$OUT/$f" || { echo "СБОРКА: $f"; fail=1; }
done

# check <программа> <ввод> <ожидаемая строка вывода "Key через пробел" справа налево или маркер>
check() {
    local out
    out=$(printf "$2" | "$OUT/$1" 2>&1)
    if grep -q 'Sanitizer\|runtime error' <<<"$out"; then
        echo "ПАМЯТЬ: $1"; fail=1
    elif ! grep -qF -- "$3" <<<"$out"; then
        echo "НЕ НАЙДЕНО в $1: $3"; fail=1
    else
        echo "OK  $1: $3"
    fi
}

# Основная программа: 3,1,4,2 -> удалить перед позицией 2 (Key 1) -> справа налево 2 4 3
check Lab6_DoublyList '4\n1\n10\n4\n2\n20\n3\n3\n5\n6\n1\n4\n25\n19\n2\n2\n' \
    "2 | 2 | 20"
check Lab6_DoublyList '4\n1\n10\n4\n2\n20\n3\n3\n5\n6\n1\n4\n25\n19\n2\n2\n' \
    "Элементов: 3"
# Удаление единственного элемента оставляет пустой список
check Lab6_DoublyList '3\n1\n5\n15\n0\n2\n' "(список пуст)"
# Перестановка позиций 0 и 1 в 1,2,3
check SR1_SwapNeighbours '1\n1\n10\n1\n2\n20\n1\n3\n30\n3\n0\n' "Справа налево (Key): 3 1 2"
# Устойчивая сортировка: data 5,1,3,1 -> ключи 2 4 3 1
check SR2_SortList '1\n1\n5\n1\n2\n1\n1\n3\n3\n1\n4\n1\n3\n' "Справа налево (Key): 1 3 4 2"
# Кольцо после удаления beg остаётся замкнутым
check SR3_CircularList '2\n1\n10\n2\n2\n20\n1\n3\n30\n5\n3\n7\n' "[OK] Кольцо замкнуто"
# Упорядоченное слияние A=1,9 и B=4 -> ключи справа налево 2 3 1
check SR4_MergeLists '1\n1\n1\n1\n2\n9\n2\n3\n4\n5\n' "Справа налево (Key): 2 3 1"

[ $fail -eq 0 ] && echo "ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ" || echo "ЕСТЬ ОШИБКИ"
exit $fail
