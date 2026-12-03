/*
 * ============================================================================
 *  ЛАБОРАТОРНАЯ РАБОТА №6. ДВУСВЯЗНЫЙ ЛИНЕЙНЫЙ СПИСОК
 * ============================================================================
 *
 *  struct Node { int key; int data; Node *prev; Node *next; }
 *  struct List { Node *beg; Node *end; int size; }
 *
 *  beg     - первый (заглавный) элемент, beg->prev == nullptr
 *  end     - последний элемент,           end->next == nullptr
 *  current - текущий элемент, относительно которого выполняется операция
 *  pv      - добавляемый / удаляемый элемент
 *
 *  Позиции считаются с 0. Ключ key уникален на всё время работы программы
 *  (ключи удалённых элементов повторно использовать нельзя). Значение data
 *  может повторяться: при операциях по значению выводятся все совпадения,
 *  а при нескольких совпадениях пользователь выбирает нужное по ключу.
 * ============================================================================
 */

#include <iostream>
#include <string>

using namespace std;

// ---------------------------------------------------------------------------
//  СТРУКТУРЫ
// ---------------------------------------------------------------------------
struct Node {
    int key;    // уникальный идентификатор
    int data;   // информационное поле (может повторяться)
    Node *prev; // указатель на левого соседа
    Node *next; // указатель на правого соседа
};

struct List {
    Node *beg; // первый элемент
    Node *end; // последний элемент
    int size;  // количество элементов
};

// ---------------------------------------------------------------------------
//  ВВОД ЦЕЛЫХ ЧИСЕЛ
// ---------------------------------------------------------------------------
bool g_eof = false; // входной поток закончился

string trim(const string& s) {
    size_t first = s.find_first_not_of(" \t\r\n");
    if (first == string::npos) return "";
    size_t last = s.find_last_not_of(" \t\r\n");
    return s.substr(first, last - first + 1);
}

// Разбор int вручную: ловит мусор, пустую строку и переполнение.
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
//  ИСТОРИЯ КЛЮЧЕЙ (ключ не освобождается при удалении элемента)
// ---------------------------------------------------------------------------
const int MAX_HISTORY = 10000;
int g_keys[MAX_HISTORY];
int g_keyCount = 0;

bool isKeyUsed(int key) {
    for (int i = 0; i < g_keyCount; ++i)
        if (g_keys[i] == key) return true;
    return false;
}

bool canCreateKey(int key) {
    if (key <= 0) {
        cout << "Ошибка: ключ должен быть положительным.\n";
        return false;
    }
    if (isKeyUsed(key)) {
        cout << "Ошибка: ключ " << key << " уже использовался.\n";
        return false;
    }
    if (g_keyCount >= MAX_HISTORY) {
        cout << "Ошибка: история ключей переполнена.\n";
        return false;
    }
    return true;
}

// Ввод ключа и значения нового элемента; ключ запрашивается до корректного.
bool inputNewNode(int& key, int& data) {
    do {
        if (!inputInt("  Ключ нового элемента (целое > 0): ", key)) return false;
    } while (!canCreateKey(key));
    return inputInt("  Значение нового элемента: ", data);
}

// ---------------------------------------------------------------------------
//  ВЫВОД АДРЕСОВ
// ---------------------------------------------------------------------------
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
//  БАЗОВЫЕ ОПЕРАЦИИ (без вывода на экран)
// ---------------------------------------------------------------------------
void initList(List& list) {
    list.beg = nullptr;
    list.end = nullptr;
    list.size = 0;
}

// Элемент по позиции 0..size-1. Двусвязность позволяет идти с ближнего конца.
Node* nodeAt(const List& list, int position) {
    if (position < 0 || position >= list.size) return nullptr;
    Node* pv;
    if (position < list.size / 2) {
        pv = list.beg;
        for (int i = 0; i < position; ++i) pv = pv->next;
    } else {
        pv = list.end;
        for (int i = list.size - 1; i > position; --i) pv = pv->prev;
    }
    return pv;
}

int positionOf(const List& list, const Node* node) {
    int position = 0;
    for (Node* pv = list.beg; pv != nullptr; pv = pv->next, ++position)
        if (pv == node) return position;
    return -1;
}

// Вставка нового элемента ПОСЛЕ current.
// current == nullptr означает вставку в начало списка (перед beg).
Node* insertAfter(List& list, Node* current, int key, int data) {
    Node* pv = new Node;
    pv->key = key;
    pv->data = data;
    pv->next = (current != nullptr) ? current->next : list.beg; // 1: связь с последующим
    pv->prev = current;                                         // 2: связь с предыдущим
    if (current != nullptr) current->next = pv;                 // 3: предыдущий -> новый
    else                    list.beg = pv;                      //    новый стал первым
    if (pv->next != nullptr) pv->next->prev = pv;               // 4: последующий -> новый
    else                     list.end = pv;                     //    новый стал последним
    ++list.size;
    g_keys[g_keyCount++] = key; // ключ навсегда занят
    return pv;
}

// Вставка ПЕРЕД current = вставка после его левого соседа.
// current == nullptr означает вставку в конец списка (после end).
Node* insertBefore(List& list, Node* current, int key, int data) {
    return insertAfter(list, (current != nullptr) ? current->prev : list.end, key, data);
}

// Исключение элемента pv из списка и освобождение памяти.
// Обрабатываются все случаи: единственный, первый, последний, средний.
void removeNode(List& list, Node* pv) {
    if (pv == list.beg) list.beg = pv->next;        // удаляем первый
    else                pv->prev->next = pv->next;  // левый сосед -> правый
    if (pv == list.end) list.end = pv->prev;        // удаляем последний
    else                pv->next->prev = pv->prev;  // правый сосед -> левый
    delete pv;
    --list.size;
}

void clearList(List& list) {
    Node* pv = list.beg;
    while (pv != nullptr) {
        Node* next = pv->next;
        delete pv;
        pv = next;
    }
    initList(list);
}

// ---------------------------------------------------------------------------
//  ВЫВОД
// ---------------------------------------------------------------------------
void printNode(const List& list, const Node* pv, const string& title) {
    cout << title << ": позиция " << positionOf(list, pv)
         << " | Key " << pv->key << " | Data " << pv->data << "\n"
         << "  адрес " << addr(pv) << " | prev " << addr(pv->prev)
         << " | next " << addr(pv->next) << "\n";
}

void printRow(int position, const Node* pv) {
    cout << position << " | " << pv->key << " | " << pv->data << " | "
         << addr(pv) << " | " << addr(pv->prev) << " | " << addr(pv->next) << "\n";
}

// Просмотр слева направо: от beg по указателям next.
void printForward(const List& list) {
    cout << "\n=== СПИСОК СЛЕВА НАПРАВО (beg -> end) ===\n";
    if (list.beg == nullptr) {
        cout << "(список пуст)\n";
        return;
    }
    cout << "Поз | Key | Data | Адрес | prev | next\n";
    int position = 0;
    for (Node* pv = list.beg; pv != nullptr; pv = pv->next) printRow(position++, pv);
    cout << "Элементов: " << list.size << "\n";
}

// Просмотр справа налево: от end по указателям prev.
void printBackward(const List& list) {
    cout << "\n=== СПИСОК СПРАВА НАЛЕВО (end -> beg) ===\n";
    if (list.end == nullptr) {
        cout << "(список пуст)\n";
        return;
    }
    cout << "Поз | Key | Data | Адрес | prev | next\n";
    int position = list.size - 1;
    for (Node* pv = list.end; pv != nullptr; pv = pv->prev) printRow(position--, pv);
    cout << "Элементов: " << list.size << "\n";
}

// Выводит все элементы со значением value, возвращает их количество.
int printMatches(const List& list, int value) {
    int found = 0;
    for (Node* pv = list.beg; pv != nullptr; pv = pv->next) {
        if (pv->data == value) {
            ++found;
            printNode(list, pv, "Совпадение " + to_string(found));
        }
    }
    if (found == 0) cout << "Элемент со значением " << value << " не найден.\n";
    return found;
}

// ---------------------------------------------------------------------------
//  ВЫБОР УКАЗАННОГО ЭЛЕМЕНТА (по позиции или по значению)
// ---------------------------------------------------------------------------
Node* findByKey(const List& list, int key) {
    for (Node* pv = list.beg; pv != nullptr; pv = pv->next)
        if (pv->key == key) return pv;
    return nullptr;
}

Node* selectByPosition(const List& list) {
    int position = 0;
    if (!inputInt("Позиция (0.." + to_string(list.size - 1) + "): ", position))
        return nullptr;
    Node* current = nodeAt(list, position);
    if (current == nullptr)
        cout << "Ошибка: позиции " << position << " нет.\n";
    return current;
}

// При нескольких совпадениях пользователь выбирает элемент по ключу.
Node* selectByValue(const List& list) {
    int value = 0;
    if (!inputInt("Значение указанного элемента: ", value)) return nullptr;
    int found = printMatches(list, value);
    if (found == 0) return nullptr;
    if (found == 1) {
        for (Node* pv = list.beg; pv != nullptr; pv = pv->next)
            if (pv->data == value) return pv;
    }
    while (!g_eof) {
        int key = 0;
        if (!inputInt("Совпадений несколько. Ключ нужного элемента: ", key)) break;
        Node* current = findByKey(list, key);
        if (current != nullptr && current->data == value) return current;
        cout << "Ошибка: среди совпадений нет элемента с ключом " << key << ".\n";
    }
    return nullptr;
}

Node* selectTarget(const List& list, bool byValue) {
    if (list.size == 0) {
        cout << "Ошибка: список пуст.\n";
        return nullptr;
    }
    return byValue ? selectByValue(list) : selectByPosition(list);
}

// ---------------------------------------------------------------------------
//  ОПЕРАЦИИ МЕНЮ
// ---------------------------------------------------------------------------
// Сосед указанного элемента: side < 0 - левый, side > 0 - правый, 0 - сам.
Node* neighbour(Node* current, int side) {
    if (side < 0) return current->prev;
    if (side > 0) return current->next;
    return current;
}

void reportMissingNeighbour(int side) {
    if (side < 0) cout << "Перед первым элементом (beg) элементов нет.\n";
    else          cout << "После последнего элемента (end) элементов нет.\n";
}

// Добавление в начало / конец списка.
void opAddEdge(List& list, bool toBeginning) {
    int key = 0, data = 0;
    if (!inputNewNode(key, data)) return;
    Node* pv = toBeginning ? insertAfter(list, nullptr, key, data)
                           : insertBefore(list, nullptr, key, data);
    printNode(list, pv, "[УСПЕХ] Добавлен элемент");
}

// Добавление перед / после указанного элемента.
void opInsert(List& list, bool after, bool byValue) {
    Node* current = selectTarget(list, byValue);
    if (current == nullptr) return;
    int key = 0, data = 0;
    if (!inputNewNode(key, data)) return;
    Node* pv = after ? insertAfter(list, current, key, data)
                     : insertBefore(list, current, key, data);
    printNode(list, pv, "[УСПЕХ] Добавлен элемент");
    printForward(list);
}

// Поиск элемента по позиции или значению, а также его соседей.
void opFind(const List& list, int side, bool byValue) {
    if (list.size == 0) {
        cout << "Список пуст.\n";
        return;
    }
    if (!byValue) {
        Node* current = selectByPosition(list);
        if (current == nullptr) return;
        Node* pv = neighbour(current, side);
        if (pv == nullptr) reportMissingNeighbour(side);
        else printNode(list, pv, side == 0 ? "Найден элемент" : "Найден сосед");
        return;
    }
    // По значению: обрабатываются все совпадения (поиск ничего не меняет).
    int value = 0;
    if (!inputInt("Значение указанного элемента: ", value)) return;
    int found = 0;
    for (Node* current = list.beg; current != nullptr; current = current->next) {
        if (current->data != value) continue;
        ++found;
        printNode(list, current, "Указанный элемент " + to_string(found));
        if (side == 0) continue;
        Node* pv = neighbour(current, side);
        if (pv == nullptr) reportMissingNeighbour(side);
        else printNode(list, pv, side < 0 ? "  элемент перед ним" : "  элемент после него");
    }
    if (found == 0) cout << "Элемент со значением " << value << " не найден.\n";
}

// Удаление указанного элемента или его соседа.
void opDelete(List& list, int side, bool byValue) {
    Node* current = selectTarget(list, byValue);
    if (current == nullptr) return;
    Node* pv = neighbour(current, side);
    if (pv == nullptr) {
        reportMissingNeighbour(side);
        cout << "Список не изменён.\n";
        return;
    }
    printNode(list, pv, "Удаляемый элемент"); // адрес выводится до delete
    removeNode(list, pv);
    cout << "[УСПЕХ] Элемент удалён.\n";
    printForward(list);
}

void opClear(List& list) {
    if (list.size == 0) {
        cout << "Список уже пуст.\n";
        return;
    }
    int confirm = 0;
    if (!inputInt("Очистить список? (1 - да, 0 - нет): ", confirm)) return;
    if (confirm != 1) {
        cout << "Очистка отменена.\n";
        return;
    }
    clearList(list);
    cout << "Список очищен, память освобождена. Ключи остаются занятыми.\n";
}

// ---------------------------------------------------------------------------
//  МЕНЮ
// ---------------------------------------------------------------------------
void printMenu(const List& list) {
    cout << "\n====================================================================\n"
            " ЛАБОРАТОРНАЯ РАБОТА №6. ДВУСВЯЗНЫЙ СПИСОК. Элементов: " << list.size << "\n"
            "====================================================================\n"
            " 1. Просмотр слева направо          2. Просмотр справа налево\n"
            " 3. Добавить в начало               4. Добавить в конец\n"
            " 5. Добавить после (по значению)    6. Добавить после (по позиции)\n"
            " 7. Добавить перед (по значению)    8. Добавить перед (по позиции)\n"
            " 9. Найти по позиции               10. Найти по значению\n"
            "11. Найти перед (по позиции)       12. Найти перед (по значению)\n"
            "13. Найти после (по позиции)       14. Найти после (по значению)\n"
            "15. Удалить по позиции             16. Удалить по значению\n"
            "17. Удалить после (по позиции)     18. Удалить после (по значению)\n"
            "19. Удалить перед (по позиции)     20. Удалить перед (по значению)\n"
            "21. Очистить список                 0. Выход\n";
}

int main() {
    List list;
    initList(list); // инициализация: beg = end = nullptr

    while (!g_eof) {
        printMenu(list);
        int choice = 0;
        if (!inputInt("Выбор: ", choice)) break;
        switch (choice) {
            case 1:  printForward(list); break;
            case 2:  printBackward(list); break;
            case 3:  opAddEdge(list, true); break;
            case 4:  opAddEdge(list, false); break;
            case 5:  opInsert(list, true, true); break;
            case 6:  opInsert(list, true, false); break;
            case 7:  opInsert(list, false, true); break;
            case 8:  opInsert(list, false, false); break;
            case 9:  opFind(list, 0, false); break;
            case 10: opFind(list, 0, true); break;
            case 11: opFind(list, -1, false); break;
            case 12: opFind(list, -1, true); break;
            case 13: opFind(list, +1, false); break;
            case 14: opFind(list, +1, true); break;
            case 15: opDelete(list, 0, false); break;
            case 16: opDelete(list, 0, true); break;
            case 17: opDelete(list, +1, false); break;
            case 18: opDelete(list, +1, true); break;
            case 19: opDelete(list, -1, false); break;
            case 20: opDelete(list, -1, true); break;
            case 21: opClear(list); break;
            case 0:  g_eof = true; break;
            default: cout << "Неверный пункт меню.\n";
        }
    }

    clearList(list);
    cout << "Программа завершена. Память освобождена.\n";
    return 0;
}
