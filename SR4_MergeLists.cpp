/*
 * Самостоятельная работа №4 к лаб. №6.
 * Слияние двусвязных списков A и B.
 *
 * 1) Сцепление A + B: хвост A связывается с головой B в обе стороны.
 *    Благодаря указателю end это O(1), без прохода по спискам.
 * 2) Упорядоченное слияние: из двух списков, отсортированных по
 *    возрастанию data, собирается один упорядоченный список за O(n + m).
 *
 * Узлы не копируются, а переходят в список A. После слияния B обнуляется,
 * иначе одни и те же узлы принадлежали бы двум спискам и удалялись дважды.
 * Ключи уникальны в обоих списках (общая история), поэтому дубликатов нет.
 */

#include <iostream>
#include <string>

using namespace std;

struct Node {
    int key;
    int data;
    Node *prev;
    Node *next;
};

struct List {
    Node *beg;
    Node *end;
    int size;
};

// ---------------------------------------------------------------------------
//  ВВОД (как в Lab6_DoublyList.cpp)
// ---------------------------------------------------------------------------
bool g_eof = false;

string trim(const string& s) {
    size_t first = s.find_first_not_of(" \t\r\n");
    if (first == string::npos) return "";
    size_t last = s.find_last_not_of(" \t\r\n");
    return s.substr(first, last - first + 1);
}

bool parseInteger(const string& text, int& value) {
    if (text.empty()) return false;
    size_t i = 0;
    bool negative = false;
    if (text[i] == '+' || text[i] == '-') {
        negative = (text[i] == '-');
        ++i;
    }
    if (i == text.size()) return false;
    long long result = 0;
    for (; i < text.size(); ++i) {
        char c = text[i];
        if (c < '0' || c > '9') return false;
        result = result * 10 + (c - '0');
        if (result > 2147483648LL) return false;
    }
    if (negative) result = -result;
    if (result > 2147483647LL) return false;
    value = static_cast<int>(result);
    return true;
}

bool inputInt(const string& prompt, int& value) {
    while (!g_eof) {
        cout << prompt;
        string line;
        if (!getline(cin, line)) {
            g_eof = true;
            cout << "\n[Конец ввода]\n";
            return false;
        }
        if (parseInteger(trim(line), value)) return true;
        cout << "Ошибка: нужно целое число в диапазоне int. Повторите.\n";
    }
    return false;
}

// ---------------------------------------------------------------------------
//  ИСТОРИЯ КЛЮЧЕЙ
// ---------------------------------------------------------------------------
const int MAX_HISTORY = 10000;
int g_keys[MAX_HISTORY];
int g_keyCount = 0;

bool canCreateKey(int key) {
    if (key <= 0) {
        cout << "Ошибка: ключ должен быть положительным.\n";
        return false;
    }
    for (int i = 0; i < g_keyCount; ++i) {
        if (g_keys[i] == key) {
            cout << "Ошибка: ключ " << key << " уже использовался.\n";
            return false;
        }
    }
    if (g_keyCount >= MAX_HISTORY) {
        cout << "Ошибка: история ключей переполнена.\n";
        return false;
    }
    return true;
}

bool inputNewNode(int& key, int& data) {
    do {
        if (!inputInt("  Ключ (целое > 0): ", key)) return false;
    } while (!canCreateKey(key));
    return inputInt("  Значение: ", data);
}

string addr(const void* pointer) {
    if (pointer == nullptr) return "nullptr";
    unsigned long long value = reinterpret_cast<unsigned long long>(pointer);
    const char digits[] = "0123456789abcdef";
    string result;
    do {
        result = digits[value % 16] + result;
        value /= 16;
    } while (value != 0);
    return "0x" + result;
}

// ---------------------------------------------------------------------------
//  СПИСОК
// ---------------------------------------------------------------------------
void initList(List& list) {
    list.beg = list.end = nullptr;
    list.size = 0;
}

void addToEnd(List& list, int key, int data) {
    Node* pv = new Node;
    pv->key = key;
    pv->data = data;
    pv->next = nullptr;
    pv->prev = list.end;
    if (list.end != nullptr) list.end->next = pv;
    else                     list.beg = pv;
    list.end = pv;
    ++list.size;
    g_keys[g_keyCount++] = key;
}

void clearList(List& list) {
    while (list.beg != nullptr) {
        Node* next = list.beg->next;
        delete list.beg;
        list.beg = next;
    }
    initList(list);
}

void printList(const List& list) {
    cout << "\n=== СЛЕВА НАПРАВО ===\n";
    if (list.beg == nullptr) {
        cout << "(список пуст)\n";
        return;
    }
    cout << "Поз | Key | Data | Адрес | prev | next\n";
    int position = 0;
    for (Node* pv = list.beg; pv != nullptr; pv = pv->next)
        cout << position++ << " | " << pv->key << " | " << pv->data << " | " << addr(pv)
             << " | " << addr(pv->prev) << " | " << addr(pv->next) << "\n";
    cout << "Справа налево (Key):";
    for (Node* pv = list.end; pv != nullptr; pv = pv->prev) cout << " " << pv->key;
    cout << "\n";
}

bool isSortedAscending(const List& list) {
    for (Node* pv = list.beg; pv != nullptr && pv->next != nullptr; pv = pv->next)
        if (pv->next->data < pv->data) return false;
    return true;
}

// Сцепление: A = A + B, B становится пустым.
void concatLists(List& a, List& b) {
    if (b.beg == nullptr) return;
    if (a.beg == nullptr) {
        a = b;
    } else {
        a.end->next = b.beg; // хвост A -> голова B
        b.beg->prev = a.end; // голова B -> хвост A (типичная ошибка - забыть)
        a.end = b.end;
        a.size += b.size;
    }
    initList(b);
}

// Упорядоченное слияние двух отсортированных списков в A, B становится пустым.
// При равных data первым идёт элемент из A (слияние устойчивое).
void mergeSorted(List& a, List& b) {
    Node* x = a.beg;
    Node* y = b.beg;
    List result;
    initList(result);
    while (x != nullptr || y != nullptr) {
        Node* pv;
        if (y == nullptr || (x != nullptr && x->data <= y->data)) {
            pv = x;
            x = x->next;
        } else {
            pv = y;
            y = y->next;
        }
        // Переносим узел pv в конец result.
        pv->prev = result.end;
        pv->next = nullptr;
        if (result.end != nullptr) result.end->next = pv;
        else                       result.beg = pv;
        result.end = pv;
    }
    result.size = a.size + b.size;
    a = result;
    initList(b);
}

// ---------------------------------------------------------------------------
//  МЕНЮ
// ---------------------------------------------------------------------------
int main() {
    List a, b;
    initList(a);
    initList(b);

    while (!g_eof) {
        cout << "\n=== СР-4. СЛИЯНИЕ ДВУСВЯЗНЫХ СПИСКОВ. A: " << a.size
             << " эл., B: " << b.size << " эл. ===\n"
                "1. Добавить элемент в конец A\n"
                "2. Добавить элемент в конец B\n"
                "3. Вывести A и B\n"
                "4. Сцепить: A = A + B\n"
                "5. Упорядоченное слияние (A и B отсортированы по возрастанию)\n"
                "6. Очистить A и B\n"
                "0. Выход\n";
        int choice = 0;
        if (!inputInt("Выбор: ", choice)) break;

        if (choice == 1 || choice == 2) {
            int key = 0, data = 0;
            if (inputNewNode(key, data)) addToEnd(choice == 1 ? a : b, key, data);
        } else if (choice == 3) {
            cout << "\nСписок A:";
            printList(a);
            cout << "\nСписок B:";
            printList(b);
        } else if (choice == 4) {
            concatLists(a, b);
            cout << "[УСПЕХ] B присоединён к концу A, B пуст.\n";
            printList(a);
        } else if (choice == 5) {
            if (!isSortedAscending(a) || !isSortedAscending(b)) {
                cout << "Ошибка: A и B должны быть отсортированы по возрастанию data.\n";
                continue;
            }
            mergeSorted(a, b);
            cout << "[УСПЕХ] Списки слиты в A с сохранением порядка, B пуст.\n";
            printList(a);
        } else if (choice == 6) {
            clearList(a);
            clearList(b);
            cout << "Списки очищены.\n";
        } else if (choice == 0) {
            break;
        } else {
            cout << "Неверный пункт меню.\n";
        }
    }

    clearList(a);
    clearList(b);
    cout << "Программа завершена.\n";
    return 0;
}
