import re

# [  5]   0.00-1.00   sec  3.37 GBytes  29.0 Gbits/sec    0   1023 KBytes
REGEXP = (r"\[\s*\d+\]\s+([\d.]+-[\d.]+)\s+sec\s+"
          r"([\d.]+)\s+[KMG]?Bytes\s+"
          r"([\d.]+)\s+[KMG]?bits/sec\s+"
          r"(\d+)\s+"
          r"([\d.]+)\s+[KMG]?Bytes")

KEYS = ('Interval', 'Transfer', 'Bitrate', 'Retr', 'Cwnd')


def parser(output):
    """Розбирає вивід iperf3 з клієнта і повертає список інтервалів.
    Якщо в тексті немає жодного інтервалу (наприклад, помилка підключення), повертає порожній список.
    """
    result = []
    for values in re.findall(REGEXP, output):
        row = dict(zip(KEYS, values))
        for key in KEYS[1:]:
            row[key] = float(row[key])
        result.append(row)
    return result
