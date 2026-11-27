import subprocess

import parser

server_ip = 'lab7-server'


def client(server_ip):
    """
    Підключається до iperf-сервера за допомогою subprocess.Popen.
    :param server_ip: Адреса сервера, до якого підключається клієнт
    :return: Повертає вивід та помилку (якщо вона є)
    """
    process = subprocess.Popen(['iperf3', '-c', server_ip, '-i', '1'],
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE,
                               text=True)
    output, error = process.communicate()
    return output, error


if __name__ == '__main__':
    result, error = client(server_ip)
    if error:
        print(error)
    else:
        for value in parser.parser(result):
            if value['Transfer'] > 2 and value['Bitrate'] > 20:
                print(value)
