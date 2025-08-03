import csv

from pprint import pprint
import re


def format_phone(phone):
    # Удаляем все нецифровые символы, кроме +
    cleaned = re.sub(r'[^\d+]', '', phone)

    # Проверяем, начинается ли номер с +7
    if cleaned.startswith('+7'):
        # Удаляем + для дальнейшей обработки
        cleaned = cleaned[2:]

    # Проверяем длину номера
    if len(cleaned) == 10:
        # Форматируем номер
        return f"+7({cleaned[:3]}){cleaned[3:6]}-{cleaned[6:]}"
    elif len(cleaned) == 11 and cleaned.startswith('7'):
        # Если номер начинается с 7 и имеет 11 цифр
        return f"+7({cleaned[1:4]}){cleaned[4:7]}-{cleaned[7:]}"

    # Обработка добавочного номера
    elif 'доб.' in phone.lower():
        # Обработка добавочного номера
        main_part, extension = phone.split('доб.', 1)
        main_part = re.sub(r'[^\d+]', '', main_part)
        extension = re.sub(r'[^\d+]', '', extension)

        if len(main_part) == 10:
            return f"+7({main_part[:3]}){main_part[3:6]}-{main_part[6:]} доб.{extension}"
        elif len(main_part) == 11 and main_part.startswith('7'):
            return f"+7({main_part[1:4]}){main_part[4:7]}-{main_part[7:]} доб.{extension}"

    # Если номер не соответствует формату, возвращаем исходный
    return phone

# Функция нормализации ФИО
def normalize_name(name):
    if not name:
        return ""
    return ' '.join(name.strip().lower().split())

# Функция сравнения ФИО
def are_names_equal(name1, name2):
    parts1 = normalize_name(name1).split()
    parts2 = normalize_name(name2).split()

    # Если одна из записей имеет пустое отчество, проверяем только фамилию и имя
    if len(parts1) == 2 or len(parts2) == 2:
        return (parts1[0] == parts2[0] and parts1[1] == parts2[1])

    return all(p1 == p2 for p1, p2 in zip(parts1, parts2))

# Функция объединения контактов
def merge_contacts(contact1, contact2):
    merged = []
    for i in range(len(contact1)):
        # Берем непустое значение из первого контакта
        if contact1[i]:
            merged.append(contact1[i])
        # Дополняем непустыми значениями из второго контакта
        elif contact2[i]:
            merged.append(contact2[i])
        else:
            merged.append("")
    return merged

# Основная функция обработки контактов
def process_contacts(contacts_list):
    fixed_contacts = []  # Список для хранения итоговых контактов
    # Основной цикл обработки каждой строки из исходного списка
    for row in contacts_list:
        # Собираем все части ФИО из первых трёх полей
        full_name_parts = []
        for field in row[:3]:
            full_name_parts.extend(field.strip().split())

        # Распределяем ФИО по отдельным полям
        if len(full_name_parts) >= 3:
            lastname = full_name_parts[0]
            firstname = full_name_parts[1]
            surname = full_name_parts[2]
        else:
            # Обработка неполных ФИО
            lastname = full_name_parts[0] if len(full_name_parts) > 0 else ""
            firstname = full_name_parts[1] if len(full_name_parts) > 1 else ""
            surname = full_name_parts[2] if len(full_name_parts) > 2 else ""

        # Собираем остальные поля
        # Извлечение остальных полей контакта
        try:
            organization = row[3].strip()
            position = row[4].strip()
            phone = format_phone(row[5].strip())
            email = row[6].strip()
        except IndexError:
            continue
        # Формирование текущего контакта
        current_contact = [
            lastname,  # Фамилия
            firstname,  # Имя
            surname,  # Отчество
            organization,  # Организация
            position,  # Должность
            phone,  # Телефон
            email  # Email
        ]

        # Нормализуем ФИО текущего контакта
        current_normalized = (
            normalize_name(current_contact[0]),
            normalize_name(current_contact[1]),
            normalize_name(current_contact[2])
        )

        # Проверяем уникальность контакта (Проверка на дубликаты)
        is_duplicate = False
        for existing_contact in fixed_contacts:
            # Нормализуем ФИО существующего контакта
            existing_normalized = (
                normalize_name(existing_contact[0]),
                normalize_name(existing_contact[1]),
                normalize_name(existing_contact[2])
            )

            # Проверка совпадения ФИО с учетом пустого отчества
            if (
                    current_normalized[0] == existing_normalized[0] and
                    current_normalized[1] == existing_normalized[1] and
                    (
                            # Случай 1: отчества совпадают
                            (current_normalized[2] == existing_normalized[2]) or
                            # Случай 2: у одного из контактов отчество пустое
                            (current_normalized[2] == "" and existing_normalized[2] != "") or
                            (current_normalized[2] != "" and existing_normalized[2] == "")
                    )
            ):
                # Объединяем контакты
                merged_contact = merge_contacts(existing_contact, current_contact)
                existing_contact[:] = merged_contact
                is_duplicate = True
                break

        # Если контакт уникальный - добавляем новый
        if not is_duplicate:
            fixed_contacts.append(current_contact)

    return fixed_contacts


if __name__ == "__main__":
    with open("phonebook_raw.csv", encoding="utf-8") as f:
        rows = csv.reader(f, delimiter=",")
        contacts_list = list(rows)

    formatted_contacts = process_contacts(contacts_list)
    pprint(formatted_contacts)

    with open("phonebook.csv", "w", encoding="utf-8") as f:
        datawriter = csv.writer(f, delimiter=',')
        datawriter.writerows(formatted_contacts)
