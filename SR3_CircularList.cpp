/*
 * Самостоятельная работа №3 к лаб. №6.
 * Кольцевой двусвязный список.
 *
 * Последний элемент ссылается на первый (end->next == beg), первый - на
 * последний (beg->prev == end). Пустых ссылок nullptr внутри кольца нет,
 * поэтому указатель end не хранится: он всегда равен beg->prev.
 * Единственный элемент ссылается сам на себя в обе стороны.
 * Любой обход идёт ровно size шагов, иначе цикл будет бесконечным.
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
//  КОЛЬЦЕВОЙ СПИСОК
// ---------------------------------------------------------------------------
void initList(List& list) {
    list.beg = nullptr;
    list.size = 0;
}

// Вставка нового элемента перед beg, то есть между end и beg.
// asFirst == true  - новый элемент становится beg (добавление в начало);
// asFirst == false - остаётся перед beg, то есть становится end (в конец).
void insertRing(List& list, int key, int data, bool asFirst) {
    Node* pv = new Node;
    pv->key = key;
    pv->data = data;
    if (list.beg == nullptr) {
        pv->next = pv; // единственный элемент замкнут сам на себя
        pv->prev = pv;
        list.beg = pv;
    } else {
        Node* end = list.beg->prev;
        pv->next = list.beg; // 1
        pv->prev = end;      // 2
        end->next = pv;      // 3
        list.beg->prev = pv; // 4
        if (asFirst) list.beg = pv;
    }
    ++list.size;
    g_keys[g_keyCount++] = key;
}

Node* findByKey(const List& list, int key) {
    Node* pv = list.beg;
    for (int i = 0; i < list.size; ++i, pv = pv->next)
        if (pv->key == key) return pv;
    return nullptr;
}

void removeNode(List& list, Node* pv) {
    if (list.size == 1) {
        list.beg = nullptr;
    } else {
        pv->prev->next = pv->next;
        pv->next->prev = pv->prev;
        if (pv == list.beg) list.beg = pv->next;
    }
    delete pv;
    --list.size;
}

void clearList(List& list) {
    Node* pv = list.beg;
    for (int i = 0; i < list.size; ++i) {
        Node* next = pv->next;
        delete pv;
        pv = next;
    }
    initList(list);
}

// Обход по кругу ровно size шагов (forward - по next, иначе по prev).
void printRing(const List& list, bool forward) {
    cout << (forward ? "\n=== ПО КРУГУ ВПЕРЁД (next) ===\n"
                     : "\n=== ПО КРУГУ НАЗАД (prev) ===\n");
    if (list.beg == nullptr) {
        cout << "(список пуст)\n";
        return;
    }
    cout << "Шаг | Key | Data | Адрес | prev | next\n";
    Node* pv = forward ? list.beg : list.beg->prev;
    for (int i = 0; i < list.size; ++i) {
        cout << i << " | " << pv->key << " | " << pv->data << " | " << addr(pv)
             << " | " << addr(pv->prev) << " | " << addr(pv->next) << "\n";
        pv = forward ? pv->next : pv->prev;
    }
    cout << "После " << list.size << " шагов снова в "
         << (forward ? "beg: " : "end: ") << addr(pv) << "\n";
}

// Проверка кольца: из beg за size шагов по next и по prev надо вернуться в beg,
// и у каждого узла должно выполняться pv->next->prev == pv.
bool checkRing(const List& list) {
    if (list.beg == nullptr) return list.size == 0;
    Node* forward = list.beg;
    Node* backward = list.beg;
    for (int i = 0; i < list.size; ++i) {
        if (forward->next->prev != forward) return false;
        forward = forward->next;
        backward = backward->prev;
    }
    return forward == list.beg && backward == list.beg;
}

// ---------------------------------------------------------------------------
//  МЕНЮ
// ---------------------------------------------------------------------------
int main() {
    List list;
    initList(list);

    while (!g_eof) {
        cout << "\n=== СР-3. КОЛЬЦЕВОЙ ДВУСВЯЗНЫЙ СПИСОК. Элементов: " << list.size << " ===\n"
                "1. Добавить в начало\n"
                "2. Добавить в конец\n"
                "3. Обход по кругу вперёд\n"
                "4. Обход по кругу назад\n"
                "5. Удалить элемент по ключу\n"
                "6. Сдвинуть начало кольца на один шаг вперёд\n"
                "7. Проверить замкнутость кольца\n"
                "8. Очистить список\n"
                "0. Выход\n";
        int choice = 0;
        if (!inputInt("Выбор: ", choice)) break;

        if (choice == 1 || choice == 2) {
            int key = 0, data = 0;
            if (inputNewNode(key, data)) insertRing(list, key, data, choice == 1);
        } else if (choice == 3 || choice == 4) {
            printRing(list, choice == 3);
        } else if (choice == 5) {
            int key = 0;
            if (!inputInt("Ключ: ", key)) break;
            Node* pv = findByKey(list, key);
            if (pv == nullptr) {
                cout << "Элемент с ключом " << key << " не найден.\n";
            } else {
                cout << "Удаляется узел " << addr(pv) << "\n";
                removeNode(list, pv);
                printRing(list, true);
            }
        } else if (choice == 6) {
            // В кольце "начало" условно: достаточно передвинуть beg.
            if (list.beg != nullptr) list.beg = list.beg->next;
            printRing(list, true);
        } else if (choice == 7) {
            cout << (checkRing(list) ? "[OK] Кольцо замкнуто, связи prev/next согласованы.\n"
                                     : "[ОШИБКА] Кольцо нарушено.\n");
        } else if (choice == 8) {
            clearList(list);
            cout << "Список очищен.\n";
        } else if (choice == 0) {
            break;
        } else {
            cout << "Неверный пункт меню.\n";
        }
    }

    clearList(list);
    cout << "Программа завершена.\n";
    return 0;
}
