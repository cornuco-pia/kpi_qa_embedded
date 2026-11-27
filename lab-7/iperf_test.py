import parser


class TestSuite():
    def test_iperf3_client_connection(self, client):
        """Позитивний: клієнт підключається, помилки немає, значення в межах норми."""
        output, error = client
        assert not error, error
        intervals = parser.parser(output)
        assert intervals, 'у виводі немає жодного інтервалу'
        for value in intervals:
            assert value['Transfer'] > 2
            assert value['Bitrate'] > 20

    def test_client_without_server(self, client_without_server):
        """Негативний 1: сервера немає, клієнт має повернути помилку підключення."""
        output, error = client_without_server
        assert 'Connection refused' in error
        assert parser.parser(output) == []

    def test_parser_bad_output(self):
        """Негативний 2: парсер не падає на тексті, де немає інтервалів."""
        assert parser.parser('iperf3: error - unable to connect to server') == []
        assert parser.parser('') == []

    def test_parser_units(self):
        """Перевірка одиниць: iperf3 сам обирає KBytes, MBytes або GBytes."""
        text = '[  5]   0.00-1.00   sec   128 KBytes   10 Mbits/sec    0   1.06 MBytes\n'
        value = parser.parser(text)[0]
        assert value['Transfer'] < 2
        assert value['Bitrate'] < 20
        assert abs(value['Cwnd'] - 1085.4) < 1
