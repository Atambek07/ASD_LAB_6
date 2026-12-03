/*
 * Самостоятельная работа №2 к лаб. №6.
 * Сортировка двусвязного списка (по полю data) методом пузырька.
 *
 * Проход по списку слева направо: если два соседних элемента стоят в
 * неправильном порядке, они меняются местами. Меняются сами узлы (той же
 * функцией swapWithNext, что в СР-1), значения не копируются. После каждого
 * прохода самый большой элемент "всплывает" в конец, поэтому следующий
 * проход на один элемент короче. Если за проход не было ни одного обмена,
 * список уже отсортирован. Сортировка устойчивая: равные не меняются.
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

// Нужно ли поставить a левее b при заданном направлении сортировки.
bool goesBefore(const Node* a, const Node* b, bool ascending) {
    return ascending ? a->data < b->data : a->data > b->data;
}

// Обмен узла a с его правым соседом b (как в СР-1).
// До: p <-> a <-> b <-> n   После: p <-> b <-> a <-> n
void swapWithNext(List& list, Node* a) {
    Node* b = a->next;
    Node* p = a->prev;
    Node* n = b->next;
    if (p != nullptr) p->next = b;
    else              list.beg = b;
    if (n != nullptr) n->prev = a;
    else              list.end = a;
    b->prev = p;
    b->next = a;
    a->prev = b;
    a->next = n;
}

void bubbleSort(List& list, bool ascending) {
    for (int pass = 0; pass < list.size - 1; ++pass) {
        bool swapped = false;
        Node* pv = list.beg;
        // За проход сравниваем size-1-pass пар: хвост уже на своих местах.
        for (int i = 0; i < list.size - 1 - pass; ++i) {
            if (goesBefore(pv->next, pv, ascending)) {
                swapWithNext(list, pv); // pv сам сдвинулся на шаг вправо
                swapped = true;
            } else {
                pv = pv->next;
            }
        }
        if (!swapped) break; // обменов не было - список отсортирован
    }
}

bool isSorted(const List& list, bool ascending) {
    for (Node* pv = list.beg; pv != nullptr && pv->next != nullptr; pv = pv->next)
        if (goesBefore(pv->next, pv, ascending)) return false;
    return true;
}

// ---------------------------------------------------------------------------
//  МЕНЮ
// ---------------------------------------------------------------------------
int main() {
    List list;
    initList(list);

    while (!g_eof) {
        cout << "\n=== СР-2. СОРТИРОВКА ДВУСВЯЗНОГО СПИСКА. Элементов: " << list.size << " ===\n"
                "1. Добавить элемент в конец\n"
                "2. Вывести список\n"
                "3. Сортировать по возрастанию data\n"
                "4. Сортировать по убыванию data\n"
                "5. Очистить список\n"
                "0. Выход\n";
        int choice = 0;
        if (!inputInt("Выбор: ", choice)) break;

        if (choice == 1) {
            int key = 0, data = 0;
            if (inputNewNode(key, data)) addToEnd(list, key, data);
        } else if (choice == 2) {
            printList(list);
        } else if (choice == 3 || choice == 4) {
            if (list.size < 2) {
                cout << "Сортировать нечего: элементов меньше двух.\n";
                continue;
            }
            bool ascending = (choice == 3);
            bubbleSort(list, ascending);
            cout << (isSorted(list, ascending) ? "[УСПЕХ] Список отсортирован.\n"
                                               : "[ОШИБКА] Порядок нарушен.\n");
            printList(list);
        } else if (choice == 5) {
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
