/*
 * Самостоятельная работа №1 к лаб. №6.
 * Перестановка двух соседних элементов двусвязного списка.
 *
 * Меняются не значения, а сами узлы: перенастраиваются указатели prev/next,
 * поэтому адреса узлов после обмена остаются прежними, а порядок меняется.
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

Node* nodeAt(const List& list, int position) {
    Node* pv = list.beg;
    for (int i = 0; pv != nullptr && i < position; ++i) pv = pv->next;
    return position < 0 ? nullptr : pv;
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

// Обмен узла a с его правым соседом b = a->next.
// До:    p <-> a <-> b <-> n
// После: p <-> b <-> a <-> n
// Меняются 6 указателей; если p или n нет, вместо них правится beg или end.
bool swapWithNext(List& list, Node* a) {
    if (a == nullptr || a->next == nullptr) return false;
    Node* b = a->next;
    Node* p = a->prev;
    Node* n = b->next;

    if (p != nullptr) p->next = b; // 1: левый сосед смотрит на b
    else              list.beg = b;
    if (n != nullptr) n->prev = a; // 2: правый сосед смотрит на a
    else              list.end = a;
    b->prev = p;                   // 3
    b->next = a;                   // 4
    a->prev = b;                   // 5
    a->next = n;                   // 6
    return true;
}

// ---------------------------------------------------------------------------
//  МЕНЮ
// ---------------------------------------------------------------------------
int main() {
    List list;
    initList(list);

    while (!g_eof) {
        cout << "\n=== СР-1. ПЕРЕСТАНОВКА СОСЕДНИХ ЭЛЕМЕНТОВ. Элементов: " << list.size << " ===\n"
                "1. Добавить элемент в конец\n"
                "2. Вывести список\n"
                "3. Поменять элемент на позиции i с элементом i+1\n"
                "4. Поменять элемент с ключом K с его правым соседом\n"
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
                cout << "Ошибка: для обмена нужно минимум 2 элемента.\n";
                continue;
            }
            Node* a = nullptr;
            int input = 0;
            if (choice == 3) {
                if (!inputInt("Позиция i (0.." + to_string(list.size - 2) + "): ", input)) break;
                a = nodeAt(list, input);
            } else {
                if (!inputInt("Ключ K: ", input)) break;
                for (Node* pv = list.beg; pv != nullptr; pv = pv->next)
                    if (pv->key == input) a = pv;
            }
            if (a == nullptr) {
                cout << "Ошибка: элемент не найден.\n";
            } else if (!swapWithNext(list, a)) {
                cout << "Ошибка: элемент последний (end), правого соседа нет.\n";
            } else {
                cout << "[УСПЕХ] Узлы переставлены (адреса не изменились).\n";
                printList(list);
            }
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
