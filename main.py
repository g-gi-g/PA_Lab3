import random
import time
import statistics


class CRC:
    
    def __init__(self, polynomial_bits='11000101110110111'):
        self.polynomial_bits = polynomial_bits
        self.polynomial = int(polynomial_bits[1:], 2)
        self.degree = len(polynomial_bits) - 1
        self.table = self._generate_table()
        self.reversed_table = self._generate_reversed_table()
    
    def _generate_table(self):
        table = []
        for i in range(256):
            crc = i << (self.degree - 8)
            for _ in range(8):
                if crc & (1 << self.degree):
                    crc = ((crc << 1) ^ self.polynomial) & ((1 << (self.degree + 1)) - 1)
                else:
                    crc = (crc << 1) & ((1 << (self.degree + 1)) - 1)
            table.append(crc)
        return table
    
    def _generate_reversed_table(self):
        table = []
        for i in range(256):
            crc = i
            for _ in range(8):
                if crc & 1:
                    crc = (crc >> 1) ^ self._reverse_polynomial(self.polynomial)
                else:
                    crc >>= 1
            table.append(crc)
        return table
    
    def _reverse_polynomial(self, poly):
        reversed_poly = 0
        for i in range(self.degree + 1):
            if poly & (1 << i):
                reversed_poly |= (1 << (self.degree - i))
        return reversed_poly
    
    def _reverse_bits(self, value, bits):
        reversed_value = 0
        for i in range(bits):
            if value & (1 << i):
                reversed_value |= (1 << (bits - 1 - i))
        return reversed_value
    
    def algorithm1_simple(self, message_bits):
        register = 0
        extended_message = message_bits + '0' * self.degree
        for bit in extended_message:
            shifted_out = (register >> self.degree) & 1
            register = (register << 1) & ((1 << (self.degree + 1)) - 1)
            if bit == '1':
                register |= 1
            if shifted_out == 1:
                register ^= self.polynomial
        return register
    
    def algorithm2_table(self, message_bits):
        register = 0
        byte_message = []
        for i in range(0, len(message_bits), 8):
            byte_str = message_bits[i:i+8].ljust(8, '0')
            byte_message.append(int(byte_str, 2))
        for byte_val in byte_message:
            top = (register >> (self.degree - 8)) & 0xFF
            register = (register << 8) & ((1 << (self.degree + 1)) - 1)
            register |= byte_val
            register ^= self.table[top]
        zero_bits = '0' * self.degree
        for bit in zero_bits:
            shifted_out = (register >> self.degree) & 1
            register = (register << 1) & ((1 << (self.degree + 1)) - 1)
            if bit == '1':
                register |= 1
            if shifted_out == 1:
                register ^= self.polynomial
        return register
    
    def algorithm3_reversed_simple(self, message_bits):
        reversed_poly = self._reverse_polynomial(self.polynomial)
        register = 0
        extended_message = '0' * self.degree + message_bits
        for bit in reversed(extended_message):
            shifted_out = register & 1
            register >>= 1
            if bit == '1':
                register |= (1 << self.degree)
            if shifted_out == 1:
                register ^= reversed_poly
        return self._reverse_bits(register, self.degree + 1)
    
    def algorithm4_reversed_table(self, message_bits):
        register = 0
        byte_message = []
        for i in range(0, len(message_bits), 8):
            byte_str = message_bits[i:i+8].ljust(8, '0')
            byte_val = int(byte_str, 2)
            byte_message.append(byte_val)
        for byte_val in reversed(byte_message):
            top_byte = (register >> (self.degree - 8)) & 0xFF
            index = top_byte ^ byte_val
            table_value = self.reversed_table[index]
            register = (register << 8) & ((1 << (self.degree + 1)) - 1)
            register ^= table_value
        reversed_poly = self._reverse_polynomial(self.polynomial)
        zero_bits = '0' * self.degree
        for bit in reversed(zero_bits):
            shifted_out = register & 1
            register >>= 1
            if bit == '1':
                register |= (1 << self.degree)
            if shifted_out == 1:
                register ^= reversed_poly
        return self._reverse_bits(register, self.degree + 1)


def generate_random_message(length=1000):
    return ''.join(str(random.randint(0, 1)) for _ in range(length))


def format_binary(value, bits=16):
    return format(value, f'0{bits}b')


def performance_analysis(crc_calculator, message_bits, num_experiments=100):
    algorithms = {
        'Простий послідовний': crc_calculator.algorithm1_simple,
        'Табличний': crc_calculator.algorithm2_table,
        'Дзеркальний послідовний': crc_calculator.algorithm3_reversed_simple,
        'Дзеркальний табличний': crc_calculator.algorithm4_reversed_table
    }
    
    results = {}
    
    print("\n" + "="*80)
    print("ПОРІВНЯЛЬНИЙ АНАЛІЗ ПРОДУКТИВНОСТІ АЛГОРИТМІВ CRC")
    print("="*80)
    print(f"Довжина повідомлення: {len(message_bits)} біт")
    print(f"Кількість експериментів: {num_experiments}")
    print(f"Поліном: {crc_calculator.polynomial_bits}")
    print("="*80)
    
    print("\nПеревірка коректності алгоритмів:")
    first_result = None
    for name, algorithm in algorithms.items():
        result = algorithm(message_bits)
        if first_result is None:
            first_result = result
        match = "[OK]" if result == first_result else "[X]"
        print(f"{match} {name}: {format_binary(result, crc_calculator.degree + 1)} ({result})")
    
    print("\n" + "-"*80)
    print("ВИМІРЮВАННЯ ЧАСУ ВИКОНАННЯ")
    print("-"*80)
    
    for name, algorithm in algorithms.items():
        times = []
        for _ in range(num_experiments):
            test_message = generate_random_message(len(message_bits))
            start_time = time.perf_counter()
            algorithm(test_message)
            end_time = time.perf_counter()
            times.append((end_time - start_time) * 1000)
        
        avg_time = statistics.mean(times)
        median_time = statistics.median(times)
        min_time = min(times)
        max_time = max(times)
        std_dev = statistics.stdev(times) if len(times) > 1 else 0
        
        results[name] = {
            'avg': avg_time,
            'median': median_time,
            'min': min_time,
            'max': max_time,
            'std': std_dev,
            'times': times
        }
        
        print(f"\n{name}:")
        print(f"  Середній час: {avg_time:.4f} мс")
        print(f"  Медіанний час: {median_time:.4f} мс")
        print(f"  Мінімальний час: {min_time:.4f} мс")
        print(f"  Максимальний час: {max_time:.4f} мс")
        print(f"  Стандартне відхилення: {std_dev:.4f} мс")
    
    print("\n" + "-"*80)
    print("ПОРІВНЯННЯ ШВИДКОДІЇ")
    print("-"*80)
    
    baseline = results['Простий послідовний']['avg']
    for name, data in results.items():
        speedup = baseline / data['avg']
        print(f"{name}: {speedup:.2f}x {'швидше' if speedup > 1 else 'повільніше'} "
              f"(від простого послідовного)")
    
    print("\n" + "="*80)
    print("АНАЛІЗ РЕСУРСНОЇ СКЛАДНОСТІ")
    print("="*80)
    print(f"1. Простий послідовний:")
    print(f"   - Часова складність: O(K + N), де K - довжина повідомлення, N - степінь поліному")
    print(f"   - Просторова складність: O(1)")
    print(f"   - Операцій на біт: ~2-3 (зсув, XOR, перевірка)")
    
    print(f"\n2. Табличний:")
    print(f"   - Часова складність: O((K + N) / 8)")
    print(f"   - Просторова складність: O(256) = O(2^8) - таблиця")
    print(f"   - Операцій на байт: ~1 (зсув, XOR з таблиці)")
    
    print(f"\n3. Дзеркальний послідовний:")
    print(f"   - Часова складність: O(K + N)")
    print(f"   - Просторова складність: O(1)")
    print(f"   - Операцій на біт: ~2-3 (зсув вправо, XOR, перевірка)")
    
    print(f"\n4. Дзеркальний табличний:")
    print(f"   - Часова складність: O((K + N) / 8)")
    print(f"   - Просторова складність: O(256) = O(2^8) - дзеркальна таблиця")
    print(f"   - Операцій на байт: ~1 (зсув, XOR з таблиці)")
    
    return results


def main():
    polynomial = '11000101110110111'
    
    print("="*80)
    print("ЛАБОРАТОРНА РОБОТА: ОБЧИСЛЕННЯ CRC")
    print("="*80)
    print(f"Утворюючий поліном: {polynomial}")
    print(f"Степінь поліному: {len(polynomial) - 1}")
    print(f"Поліном (hex): 0x{int(polynomial[1:], 2):04X}")
    
    crc = CRC(polynomial)
    
    K = 1000
    message = generate_random_message(K)
    
    print(f"\nВхідне повідомлення (перші 100 біт): {message[:100]}...")
    print(f"Довжина повідомлення: {len(message)} біт")
    
    print("\n" + "="*80)
    print("ОБЧИСЛЕННЯ CRC РІЗНИМИ АЛГОРИТМАМИ")
    print("="*80)
    
    result1 = crc.algorithm1_simple(message)
    result2 = crc.algorithm2_table(message)
    result3 = crc.algorithm3_reversed_simple(message)
    result4 = crc.algorithm4_reversed_table(message)
    
    print(f"\n1. Простий послідовний алгоритм:")
    print(f"   CRC = {format_binary(result1, crc.degree + 1)} ({result1})")
    
    print(f"\n2. Табличний алгоритм:")
    print(f"   CRC = {format_binary(result2, crc.degree + 1)} ({result2})")
    
    print(f"\n3. Дзеркальний послідовний алгоритм:")
    print(f"   CRC = {format_binary(result3, crc.degree + 1)} ({result3})")
    
    print(f"\n4. Дзеркальний табличний алгоритм:")
    print(f"   CRC = {format_binary(result4, crc.degree + 1)} ({result4})")
    
    if result1 == result2 == result3 == result4:
        print("\n[OK] Всі алгоритми дали однаковий результат!")
    else:
        print("\n[X] УВАГА: Результати алгоритмів відрізняються!")
        print(f"   Результат 1: {result1}")
        print(f"   Результат 2: {result2}")
        print(f"   Результат 3: {result3}")
        print(f"   Результат 4: {result4}")
    
    num_experiments = 100
    performance_analysis(crc, message, num_experiments)


if __name__ == "__main__":
    main()

