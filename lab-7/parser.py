import re

# [  5]   0.00-1.00   sec  3.37 GBytes  29.0 Gbits/sec    0   1023 KBytes
REGEXP = (r"\[\s*\d+\]\s+([\d.]+-[\d.]+)\s+sec\s+"
          r"([\d.]+)\s+([KMG]?)Bytes\s+"
          r"([\d.]+)\s+([KMG]?)bits/sec\s+"
          r"(\d+)\s+"
          r"([\d.]+)\s+([KMG]?)Bytes")

KEYS = ('Interval', 'Transfer', 'Bitrate', 'Retr', 'Cwnd')

# iperf3 сам вибирає одиниці (KBytes, MBytes, GBytes), тому приводимо числа до однакових:
# Transfer - в MBytes, Bitrate - в Mbits/sec, Cwnd - в KBytes
TO_MBYTES = {'': 1 / 1024 ** 2, 'K': 1 / 1024, 'M': 1, 'G': 1024}
TO_MBITS = {'': 1e-6, 'K': 1e-3, 'M': 1, 'G': 1000}
TO_KBYTES = {'': 1 / 1024, 'K': 1, 'M': 1024, 'G': 1024 ** 2}


def parser(output):
    """Розбирає вивід iperf3 з клієнта і повертає список інтервалів.
    Якщо в тексті немає жодного інтервалу (наприклад, помилка підключення), повертає порожній список.
    """
    result = []
    for interval, transfer, t_unit, bitrate, b_unit, retr, cwnd, c_unit in re.findall(REGEXP, output):
        values = (interval,
                  round(float(transfer) * TO_MBYTES[t_unit], 2),
                  round(float(bitrate) * TO_MBITS[b_unit], 2),
                  float(retr),
                  round(float(cwnd) * TO_KBYTES[c_unit], 1))
        result.append(dict(zip(KEYS, values)))
    return result
