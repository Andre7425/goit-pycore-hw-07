
from collections import UserDict
from datetime import datetime, date, timedelta

# ----------------------------------------------------------------
# --- БЛОК 1: Логіка класів (з попереднього завдання) ---
# ----------------------------------------------------------------

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value):
        if not (len(value) == 10 and value.isdigit()):
            raise ValueError("Телефон має складатися рівно з 10 цифр.")
        super().__init__(value)

class Birthday(Field):
    def __init__(self, value):
        try:
            date_obj = datetime.strptime(value, "%d.%m.%Y").date()
            super().__init__(date_obj)
        except ValueError:
            raise ValueError("Неправильний формат дати. Використовуйте ДД.ММ.РРРР")

class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_str):
        try:
            phone = Phone(phone_str)
            self.phones.append(phone)
            return True  # Успішне додавання
        except ValueError as e:
            print(f"Помилка валідації телефону: {e}")
            return False

    def add_birthday(self, birthday_str):
        try:
            self.birthday = Birthday(birthday_str)
            return True
        except ValueError as e:
            print(f"Помилка валідації дня народження: {e}")
            return False

    def remove_phone(self, phone_str):
        phone_to_remove = self.find_phone(phone_str)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)
            return True
        return False

    def edit_phone(self, old_phone_str, new_phone_str):
        try:
            # Валідуємо новий номер перед зміною
            new_phone = Phone(new_phone_str)
            phone_to_edit = self.find_phone(old_phone_str)
            
            if phone_to_edit:
                index = self.phones.index(phone_to_edit)
                self.phones[index] = new_phone
                return True
            else:
                return False # Старий телефон не знайдено
        except ValueError as e:
            print(f"Помилка валідації нового телефону: {e}")
            return False

    def find_phone(self, phone_str):
        for phone in self.phones:
            if phone.value == phone_str:
                return phone
        return None

    def __str__(self):
        birthday_str = ""
        if self.birthday:
            birthday_str = f", birthday: {self.birthday.value.strftime('%d.%m.%Y')}"
            
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}{birthday_str}"

class AddressBook(UserDict):
    def add_record(self, record: Record):
        name_key = record.name.value
        self.data[name_key] = record

    def find(self, name: str):
        return self.data.get(name)

    def delete(self, name: str):
        if name in self.data:
            del self.data[name]
            return True
        return False

    def get_upcoming_birthdays(self):
        today = date.today()
        upcoming_birthdays = []

        for record in self.data.values():
            if record.birthday:
                birthday_date = record.birthday.value
                birthday_this_year = birthday_date.replace(year=today.year)

                if birthday_this_year < today:
                    birthday_this_year = birthday_date.replace(year=today.year + 1)
                
                days_to_birthday = (birthday_this_year - today).days
                if 0 <= days_to_birthday < 7:
                    congratulation_date = birthday_this_year
                    weekday = birthday_this_year.weekday()

                    if weekday == 5: # Субота
                        congratulation_date += timedelta(days=2)
                    elif weekday == 6: # Неділя
                        congratulation_date += timedelta(days=1)
                    
                    upcoming_birthdays.append({
                        "name": record.name.value,
                        "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                    })
        
        return upcoming_birthdays

# ----------------------------------------------------------------
# --- БЛОК 2: Логіка бота (декоратор, парсер, функції) ---
# ----------------------------------------------------------------

def input_error(func):
    """
    Декоратор для обробки помилок вводу.
    """
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Give me name and phone please."
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Not enough arguments."
    return inner

def parse_input(user_input):
    """
    Розбиває введений рядок на команду та аргументи.
    """
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args

@input_error
def add_contact(args, book: AddressBook):
    """
    Обробник для команди 'add'.
    Додає контакт або оновлює телефон існуючого.
    """
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    
    if phone:
        # Клас Phone сам валідує номер
        record.add_phone(phone)
    
    return message

@input_error
def change_contact(args, book: AddressBook):
    """
    Обробник для команди 'change'.
    """
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    if record:
        if record.edit_phone(old_phone, new_phone):
            return "Contact phone changed."
        else:
            return "Error while changing phone." # Помилка (напр. старий не знайдено)
    else:
        raise KeyError # "Contact not found."

@input_error
def show_phone(args, book: AddressBook):
    """
    Обробник для команди 'phone'.
    """
    name, *_ = args
    record = book.find(name)
    if record:
        return str(record) # Використовуємо __str__ з Record
    else:
        raise KeyError # "Contact not found."

def show_all(book: AddressBook):
    """
    Обробник для команди 'all'.
    """
    if not book.data:
        return "No contacts found."
    
    # Збираємо всі записи в один рядок, розділяючи їх новим рядком
    return "\n".join(str(record) for record in book.data.values())

# --- НОВІ ОБРОБНИКИ ---

@input_error
def add_birthday(args, book: AddressBook):
    """
    Обробник для 'add-birthday'.
    """
    name, birthday_str, *_ = args
    record = book.find(name)
    if record:
        if record.add_birthday(birthday_str):
            return "Birthday added."
        else:
            return "Failed to add birthday (see error above)."
    else:
        raise KeyError # "Contact not found."

@input_error
def show_birthday(args, book: AddressBook):
    """
    Обробник для 'show-birthday'.
    """
    name, *_ = args
    record = book.find(name)
    if record:
        if record.birthday:
            return f"{name}'s birthday: {record.birthday.value.strftime('%d.%m.%Y')}"
        else:
            return "Birthday not set for this contact."
    else:
        raise KeyError # "Contact not found."

def birthdays(book: AddressBook):
    """
    Обробник для 'birthdays'.
    """
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays in the next 7 days."
    
    message = "Upcoming birthdays:\n"
    for entry in upcoming:
        message += f"{entry['name']}: {entry['congratulation_date']}\n"
    return message.strip()

# ----------------------------------------------------------------
# --- БЛОК 3: Головна функція (цикл програми) ---
# ----------------------------------------------------------------

def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(book))

        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()
    