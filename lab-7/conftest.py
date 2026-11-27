import configparser
import os
import time
import subprocess

import paramiko
import pytest

config = configparser.ConfigParser()
config.read(os.path.join(os.path.dirname(__file__), 'lab.conf'))

server_ip = config['server']['host']
username = config['server']['user']
password = config['server']['password']

PID_FILE = '/tmp/iperf3_server.pid'

def run_client():
    """Запускає iperf3-клієнт через subprocess, повертає вивід та помилку."""
    process = subprocess.Popen(['iperf3', '-c', server_ip, '-i', '1'],
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE,
                               text=True)
    try:
        output, error = process.communicate(timeout=60)
    except subprocess.TimeoutExpired:
        # якщо iperf завис, вбиваємо його, щоб не лишалось зайвих процесів
        process.kill()
        output, error = process.communicate()
        error += 'timeout'
    return output, error

@pytest.fixture(scope='function')
def server():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(server_ip, username=username, password=password)
    # -D запускає iperf3 у фоні, -I записує його pid у файл, щоб потім зупинити саме його
    stdin, stdout, stderr = ssh.exec_command(f'iperf3 -s -D -I {PID_FILE}')
    stdout.channel.recv_exit_status()
    error = stderr.read().decode()
    time.sleep(1)

    yield error

    # teardown: зупиняємо iperf3 і закриваємо ssh
    stdin, stdout, stderr = ssh.exec_command(f'kill $(cat {PID_FILE}); rm -f {PID_FILE}')
    stdout.channel.recv_exit_status()
    ssh.close()

@pytest.fixture(scope='function')
def client(server):
    """Підключається до iperf-сервера (спершу піднімається server). Повертає вивід і помилку."""
    return run_client()


@pytest.fixture(scope='function')
def client_without_server():
    """Те саме, але сервер не піднімаємо: для перевірки помилки підключення."""
    return run_client()
