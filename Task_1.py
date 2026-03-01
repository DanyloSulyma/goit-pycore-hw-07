from collections import UserDict
from datetime import datetime, timedelta



def parse_input(user_input):
    if not user_input.strip():
        return "empty", []
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError:
            return "Contact not found."
        except ValueError:
            return "Give me name and phone please."
        except IndexError:
            return "Enter user name."

    return inner

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    # Ім'я є обов'язковим полем
    pass

class Phone(Field):
    def __init__(self, value):
        # Валідація: номер має складатися рівно з 10 цифр
        if not (len(value) == 10 and value.isdigit()):
            raise ValueError("Номер телефону має містити 10 цифр.")
        super().__init__(value)

class Birthday(Field):
    def __init__(self, value):
        # Валідація: дата має бути у форматі "DD.MM.YYYY"
        try:
            datetime.strptime(value, "%d.%m.%Y")
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        super().__init__(value)

class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def add_phone(self, phone_number):
        self.phones.append(Phone(phone_number))

    def remove_phone(self, phone_number):
        # Шукаємо телефон у списку за значенням value
        phone_to_remove = self.find_phone(phone_number)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)

    def edit_phone(self, old_number, new_number):
        # Перевіряємо новий номер перед редагуванням
        new_phone = Phone(new_number) 
        for i, phone in enumerate(self.phones):
            if phone.value == old_number:
                self.phones[i] = new_phone
                return
        raise ValueError(f"Номер {old_number} не знайдено.")

    def find_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None

    def __str__(self):
        phones_str = '; '.join(p.value for p in self.phones) if self.phones else "No phones"
        birthday_str = f", birthday: {self.birthday.value}" if self.birthday else ""
        return f"Contact name: {self.name.value}, phones: {phones_str}{birthday_str}"

class AddressBook(UserDict):
    def add_record(self, record):
        # Використовуємо ім'я як ключ для словника self.data
        self.data[record.name.value] = record

    def find(self, name):
        # Повертає запис або None, якщо не знайдено
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        upcoming_birthdays = []
        for record in self.data.values():
            if record.birthday:
                birthday = datetime.strptime(record.birthday.value, "%d.%m.%Y").date()
                birthday_this_year = birthday.replace(year=today.year)
                if birthday_this_year < today:
                    birthday_this_year = birthday_this_year.replace(year=today.year + 1)
                days_until_birthday = (birthday_this_year - today).days
                if 0 <= days_until_birthday <= 7:
                    congratulation_date = birthday_this_year
                    weekday = congratulation_date.weekday()
                    if weekday == 5:
                        congratulation_date += timedelta(days=2)
                    elif weekday == 6:
                        congratulation_date += timedelta(days=1)
                    upcoming_birthdays.append({
                        "name": record.name.value,
                        "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                    })
        return upcoming_birthdays

@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message


@input_error
def change_contact(args, book: AddressBook):
    if len(args) != 3:
        raise ValueError
    name, old_phone, new_phone = args
    record = book.find(name)
    if record is None:
        raise KeyError
    record.edit_phone(old_phone, new_phone)
    return "Contact updated."


@input_error
def show_phone(args, book: AddressBook):
    if len(args) < 1:
        raise IndexError
    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError
    return f"{name}: {', '.join(phone.value for phone in record.phones)}"


@input_error
def show_all(book: AddressBook):
    if not book:
        return "Contact list is empty."
    result = ""
    for record in book.values():
        result += f"{record}\n"
    return result.strip()


@input_error
def add_birthday(args, book: AddressBook):
    if len(args) < 2:
        raise IndexError
    name = args[0]
    birthday = args[1]
    record = book.find(name)
    if record is None:
        raise KeyError
    record.add_birthday(birthday)
    return "Birthday added."


@input_error
def show_birthday(args, book: AddressBook):
    if len(args) < 1:
        raise IndexError
    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError
    if record.birthday is None:
        return f"{name} has no birthday set."
    return f"{name}: {record.birthday.value}"


@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays in the next 7 days."
    result = ""
    for item in upcoming:
        result += f"{item['name']}: {item['congratulation_date']}\n"
    return result.strip()


def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")

    commands = {
        "add": add_contact,
        "change": change_contact,
        "phone": show_phone,
        "all": show_all,
        "add-birthday": add_birthday,
        "show-birthday": show_birthday,
        "birthdays": birthdays,
    }

    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "empty":
            continue

        elif command in commands:
            handler = commands[command]
            if command in ["all", "birthdays"]:
                print(handler(book) if command == "all" else handler(args, book))
            else:
                print(handler(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()