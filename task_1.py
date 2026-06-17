import struct
from typing import List, Tuple
import sys

def parse_binary_file(filename: str) -> Tuple[int, List[dict]]:
    """
    Парсит бинарный файл с данными о температуре.
    
    Возвращает кортеж (версия, список записей)
    """
    records = []
    
    with open(filename, 'rb') as f:
        signature = f.read(4)
        if signature != b'DATA':
            raise ValueError(f"Неверная сигнатура файла: {signature}")
        
        version_bytes = f.read(2)
        version = struct.unpack('<H', version_bytes)[0]
        
        records_count_bytes = f.read(4)
        records_count = struct.unpack('<I', records_count_bytes)[0]
        
        print(f"Версия формата: {version}")
        print(f"Количество записей: {records_count}")
        print("-" * 50)
        
        for i in range(records_count):
            record_data = f.read(15)
            if len(record_data) < 15:
                print(f"Предупреждение: достигнут конец файла на записи {i+1}")
                break
            
            timestamp, record_id, temp_raw, flags = struct.unpack('<Q I h B', record_data)
            
            temperature = temp_raw / 100.0
            
            record = {
                'timestamp': timestamp,
                'id': record_id,
                'temperature': temperature,
                'flags': flags,
                'flags_binary': format(flags, '08b')
            }
            
            records.append(record)
    
    return version, records

def calculate_statistics(records: List[dict]) -> dict:
    """Вычисляет статистику по записям"""
    if not records:
        return {
            'total_records': 0,
            'avg_temperature': 0,
            'active_flags_count': 0,
            'records_with_flags': 0
        }
    
    total_temp = 0
    active_flags_count = 0
    records_with_flags = 0
    
    for record in records:
        total_temp += record['temperature']
        
        flags = record['flags']
        bits_set = bin(flags).count('1')
        
        if bits_set > 0:
            active_flags_count += bits_set
            records_with_flags += 1
    
    avg_temp = total_temp / len(records)
    
    return {
        'total_records': len(records),
        'avg_temperature': avg_temp,
        'active_flags_count': active_flags_count,
        'records_with_flags': records_with_flags
    }

def print_records(records: List[dict], max_display: int = 10):
    """Выводит записи в читаемом формате"""
    if not records:
        print("Нет записей для отображения")
        return
    
    print(f"\nЗаписи (показаны первые {min(max_display, len(records))}):")
    print("=" * 70)
    
    for i, record in enumerate(records[:max_display]):
        print(f"Запись #{i+1}:")
        print(f"  Timestamp:    {record['timestamp']}")
        print(f"  ID:           {record['id']}")
        print(f"  Температура:  {record['temperature']:.2f}°C")
        print(f"  Флаги:        {record['flags_binary']} (dec: {record['flags']})")
        print("-" * 70)

def print_statistics(stats: dict):
    """Выводит статистику"""
    print("\n" + "=" * 70)
    print("СТАТИСТИКА:")
    print("=" * 70)
    print(f"Всего записей:              {stats['total_records']}")
    print(f"Средняя температура:        {stats['avg_temperature']:.2f}°C")
    print(f"Всего активных флагов:      {stats['active_flags_count']}")
    print(f"Записей с активными флагами: {stats['records_with_flags']}")
    
    if stats['records_with_flags'] > 0:
        avg_flags = stats['active_flags_count'] / stats['records_with_flags']
        print(f"Среднее флагов на запись:   {avg_flags:.1f}")

def create_test_file(filename: str):
    """Создает тестовый бинарный файл для демонстрации"""
    import random
    
    records_count = 20
    
    with open(filename, 'wb') as f:
        f.write(b'DATA')
        f.write(struct.pack('<H', 1))  # версия 1
        f.write(struct.pack('<I', records_count))
        
        base_timestamp = 1000000
        for i in range(records_count):
            timestamp = base_timestamp + i * 3600  # каждый час
            record_id = 1000 + i
            temp_raw = random.randint(-1000, 4000)  # от -10°C до 40°C
            flags = random.randint(0, 7)  # случайные флаги (3 младших бита)
            
            f.write(struct.pack('<Q I h B', 
                              timestamp, 
                              record_id, 
                              temp_raw, 
                              flags))

def main():
    test_filename = "temperature_data.bin"
    print(f"Создание тестового файла: {test_filename}")
    create_test_file(test_filename)
    
    try:
        print(f"\nПарсинг файла: {test_filename}")
        version, records = parse_binary_file(test_filename)
        
        print_records(records, max_display=5)
        
        stats = calculate_statistics(records)
        print_statistics(stats)
        
    except FileNotFoundError:
        print(f"Ошибка: файл '{test_filename}' не найден")
    except ValueError as e:
        print(f"Ошибка формата: {e}")
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")

if __name__ == "__main__":
    main()