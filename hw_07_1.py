

from collections import UserDict
from datetime import datetime, date, timedelta

# --- Базовий клас для полів ---
class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

# --- Клас для імені ---
class Name(Field):
    # Поки що не додаємо логіки, лише наслідуємо
    pass

# --- Клас для телефону з валідацією ---
class Phone(Field):
    def __init__(self, value):
        # Перевірка на 10 цифр
        if not (len(value) == 10 and value.isdigit()):
            raise ValueError("Телефон має складатися рівно з 10 цифр.")
        # ініціалізація з батьківського класу
        super().__init__(value)

# --- НОВИЙ КЛАС: Клас для дня народження з валідацією ---
class Birthday(Field):
    def __init__(self, value):
        try:
            # Перетворюємо рядок на об'єкт date
            # і зберігаємо його в self.value батьківського класу
            date_obj = datetime.strptime(value, "%d.%m.%Y").date()
            super().__init__(date_obj)
        except ValueError:
            raise ValueError("Неправильний формат дати. Використовуйте ДД.ММ.РРРР")

# --- ОНОВЛЕНИЙ КЛАС: Клас для запису контакту ---
class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None  # Новий атрибут для дня народження

    def add_phone(self, phone_str):
        """
        Додає новий телефон до запису.
        """
        try:
            phone = Phone(phone_str)
            self.phones.append(phone)
        except ValueError as e:
            print(f"Помилка при додаванні телефону: {e}")

    # --- НОВИЙ МЕТОД: Додавання дня народження ---
    def add_birthday(self, birthday_str):
        """
        Додає або оновлює день народження.
        """
        try:
            self.birthday = Birthday(birthday_str)
            print(f"Для {self.name.value} додано день народження.")
        except ValueError as e:
            print(f"Помилка при додаванні дня народження: {e}")

    def find_phone(self, phone_str):
        """
        Шукає об'єкт Phone за його рядковим представленням (номером).
        """
        for phone in self.phones:
            if phone.value == phone_str:
                return phone
        return None

    def remove_phone(self, phone_str):
        """
        Видаляє телефон зі списку за його номером.
        """
        phone_to_remove = self.find_phone(phone_str)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)
        else:
            print(f"Телефон {phone_str} не знайдено для видалення.")

    def edit_phone(self, old_phone_str, new_phone_str):
        """
        Редагує телефон. Знаходить старий номер та замінює його на новий.
        """
        try:
            new_phone = Phone(new_phone_str)
        except ValueError as e:
            print(f"Помилка при редагуванні: {e}")
            return

        found = False
        for i, phone in enumerate(self.phones):
            if phone.value == old_phone_str:
                self.phones[i] = new_phone
                found = True
                break
        
        if not found:
            print(f"Старий телефон {old_phone_str} не знайдено.")

    # --- ОНОВЛЕНИЙ МЕТОД __str__ ---
    def __str__(self):
        # Форматуємо день народження для виведення, якщо він існує
        birthday_str = ""
        if self.birthday:
            birthday_str = f", birthday: {self.birthday.value.strftime('%d.%m.%Y')}"
            
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}{birthday_str}"

# --- ОНОВЛЕНИЙ КЛАС: Клас Адресної Книги ---
class AddressBook(UserDict):
    def add_record(self, record: Record):
        """
        Додає запис (record) до self.data.
        """
        name_key = record.name.value
        self.data[name_key] = record

    def find(self, name: str):
        """
        Знаходить запис за іменем (name).
        """
        return self.data.get(name)

    def delete(self, name: str):
        """
        Видаляє запис за іменем (name).
        """
        if name in self.data:
            del self.data[name]
        else:
            print(f"Контакт з іменем {name} не знайдено.")

    # --- НОВИЙ МЕТОД: Отримання майбутніх днів народження ---
    def get_upcoming_birthdays(self):
        """
        Повертає список користувачів, яких потрібно привітати 
        на наступному тижні (з урахуванням вихідних).
        """
        today = date.today()
        upcoming_birthdays = []

        for record in self.data.values():
            # Перевіряємо, чи є у контакта день народження
            if record.birthday:
                birthday_date = record.birthday.value
                
                # Визначаємо дату дня народження в поточному році
                birthday_this_year = birthday_date.replace(year=today.year)

                # Якщо день народження вже минув, беремо наступний рік
                if birthday_this_year < today:
                    birthday_this_year = birthday_date.replace(year=today.year + 1)
                
                # Перевіряємо, чи день народження протягом наступних 7 днів
                days_to_birthday = (birthday_this_year - today).days
                if 0 <= days_to_birthday < 7:
                    
                    # Визначаємо день привітання (переносимо з вихідних)
                    congratulation_date = birthday_this_year
                    weekday = birthday_this_year.weekday()

                    if weekday == 5: # Субота
                        congratulation_date += timedelta(days=2)
                    elif weekday == 6: # Неділя
                        congratulation_date += timedelta(days=1)
                    
                    # Додаємо до списку
                    upcoming_birthdays.append({
                        "name": record.name.value,
                        "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                    })
        
        return upcoming_birthdays

# --- КОД ДЛЯ ПЕРЕВІРКИ ---
 
if __name__ == '__main__':
    # Створення нової адресної книги
    book = AddressBook()

    # Створення запису для John
    john_record = Record("John")
    john_record.add_phone("1234567890")
    john_record.add_phone("5555555555")
    # Додаємо день народження
    john_record.add_birthday("23.01.1985")
    
    # Додавання запису John до адресної книги
    book.add_record(john_record)

    # Створення та додавання нового запису для Jane
    jane_record = Record("Jane")
    jane_record.add_phone("9876543210")
    # Спробуємо додати невалідний день народження
    print("\n--- Спроба додати невалідний ДН для Jane ---")
    jane_record.add_birthday("32-12-1990") # Повинна вивести помилку
    book.add_record(jane_record)

    # Виведення всіх записів у книзі (з ДН)
    print("\n--- Всі записи ---")
    for name, record in book.data.items():
        print(record)

    # Знаходження та редагування телефону для John
    john = book.find("John")
    john.edit_phone("1234567890", "1112223333")

    print("\n--- John після редагування ---")
    print(john)

    # Пошук конкретного телефону у записі John
    print("\n--- Пошук телефону 5555555555 у John ---")
    found_phone = john.find_phone("5555555555")
    print(f"{john.name}: {found_phone}")

    # Видалення запису Jane
    book.delete("Jane")
    print("\n--- Всі записи після видалення Jane ---")
    for name, record in book.data.items():
        print(record)

    # --- Перевірка майбутніх днів народження ---
    # Додамо кілька контактів для демонстрації
    # (Припускаємо, що сьогоднішня дата близька до 05.11.2025)
    
    bill_record = Record("Bill")
    bill_record.add_birthday("09.11.1992") # Неділя
    book.add_record(bill_record)
    
    ben_record = Record("Ben")
    ben_record.add_birthday("08.11.1988") # Субота
    book.add_record(ben_record)

    steve_record = Record("Steve")
    steve_record.add_birthday("07.11.1995") # П'ятниця
    book.add_record(steve_record)
    
    anna_record = Record("Anna")
    anna_record.add_birthday("05.11.1995") # Сьогодні
    book.add_record(anna_record)

    print("\n--- Перевірка майбутніх днів народження (протягом 7 днів) ---")
    # Цей список буде залежати від поточної дати запуску
    upcoming = book.get_upcoming_birthdays()
    if upcoming:
        print("Список привітань на тиждень:", upcoming)
    else:
        print("Наступного тижня дні народження відсутні.")