import sys
import re
from PySide6.QtWidgets import QApplication, QMainWindow
from workmate import Ui_MainWindow


class Calculator(QMainWindow):
    def __init__(self):
        super(Calculator, self).__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        #вводим состояния
        self.last_result = None
        self.is_error = False

        #циферки
        self.ui.btn_0.clicked.connect(lambda: self.add_digit('0'))
        self.ui.btn_00.clicked.connect(lambda: self.add_digit('00'))
        self.ui.btn_1.clicked.connect(lambda: self.add_digit('1'))
        self.ui.btn_2.clicked.connect(lambda: self.add_digit('2'))
        self.ui.btn_3.clicked.connect(lambda: self.add_digit('3'))
        self.ui.btn_4.clicked.connect(lambda: self.add_digit('4'))
        self.ui.btn_5.clicked.connect(lambda: self.add_digit('5'))
        self.ui.btn_6.clicked.connect(lambda: self.add_digit('6'))
        self.ui.btn_7.clicked.connect(lambda: self.add_digit('7'))
        self.ui.btn_8.clicked.connect(lambda: self.add_digit('8'))
        self.ui.btn_9.clicked.connect(lambda: self.add_digit('9'))

        #действия
        #очистка и точка
        self.ui.btn_ce.clicked.connect(self.clear_entry)
        self.ui.btn_on.clicked.connect(self.clear_entry)
        self.ui.btn_dota.clicked.connect(self.add_point)

        #операции, кроме болванок и равно
        self.ui.btn_plus.clicked.connect(lambda: self.add_operation('+'))
        self.ui.btn_minus.clicked.connect(lambda: self.add_operation('-'))
        self.ui.btn_multi.clicked.connect(lambda: self.add_operation('*'))
        self.ui.btn_divide.clicked.connect(lambda: self.add_operation('/'))
        self.ui.btn_equal.clicked.connect(self.on_equal)

    #ввод функций
    def add_digit(self, btn_text: str) -> None:
        if self.is_error:
            self.ui.le_entry.setText(btn_text)
            self.is_error = False
            self.last_result = None
            return

        if self.ui.le_entry.text() == '0':
            self.ui.le_entry.setText(btn_text)
        else:
            self.ui.le_entry.setText(self.ui.le_entry.text() + btn_text)

    def add_point(self) -> None:
        if self.is_error:
            self.ui.le_entry.setText('0.')
            self.is_error = False
            self.last_result = None
            return

        if '.' not in self.ui.le_entry.text():
            self.ui.le_entry.setText(self.ui.le_entry.text() + '.')

    def clear_entry(self) -> None:
        self.ui.le_entry.setText('0')

    def add_operation(self, op: str) -> None:
        if self.is_error:
            return

        text = self.ui.le_entry.text()
        if not text:
            if op == '-':
                self.ui.le_entry.setText('-')
            return

        if self.last_result is not None and text == str(self.last_result):
            self.ui.le_entry.setText(str(self.last_result) + op)
            self.last_result = None
            return

        last_char = text[-1]
        if last_char in '+-*/':
            if op == '-' and last_char != '-':
                self.ui.le_entry.setText(text + op)
                return
            return

        if last_char == '.':
            text = text[:-1]
            self.ui.le_entry.setText(text + op)
            return

        self.ui.le_entry.setText(text + op)

    def on_equal(self) -> None:
        if self.is_error:
            return

        text = self.ui.le_entry.text()
        if not text:
            return

        if text[-1] in '+-*/':
            text = text[:-1]
            if not text:
                return
            self.ui.le_entry.setText(text)

        try:
            result = self._evaluate(text)
            if result.is_integer():
                result_str = str(int(result))
            else:
                result_str = str(result)
            self.ui.le_entry.setText(result_str)
            self.last_result = result
            self.is_error = False
        except (ZeroDivisionError, ValueError, SyntaxError):
            self.ui.le_entry.setText('Ошибка!')
            self.is_error = True
            self.last_result = None

    def _evaluate(self, expr: str) -> float:
        expr = expr.replace(' ', '')
        if not expr:
            return 0.0

        tokens = re.findall(r'(\d+\.?\d*|\.\d+|\+|\-|\*|\/)', expr)
        if not tokens:
            raise ValueError('Пустое выражение')

        #обработка когда пользователь сделает - перед числом(унарный минус)
        processed = []
        i = 0
        while i < len(tokens):
            token = tokens[i]
            if token == '-' and (i == 0 or tokens[i-1] in '+-*/'):
                if i + 1 < len(tokens) and re.match(r'[\d.]+', tokens[i+1]):
                    processed.append('-' + tokens[i+1])
                    i += 2
                else:
                    raise ValueError('Некорректный унарный минус')
            else:
                processed.append(token)
                i += 1

        #проверка на нули
        for token in processed:
            #проверка токена если оно число
            if re.match(r'^-?\d+\.?\d*$', token) or re.match(r'^-?\.\d+$', token):
                num_str = token.lstrip('-')   # убираем знак
                # если есть точка, разделяем на целую и дробную части
                if '.' in num_str:
                    int_part, frac_part = num_str.split('.', 1)
                    # если целая часть существует и начинается с 0 и длина больше 1 то ошибка
                    if int_part and int_part.startswith('0') and len(int_part) > 1:
                        raise ValueError('Число с ведущими нулями недопустимо')
                else:
                    #если целое число
                    if num_str.startswith('0') and len(num_str) > 1:
                        raise ValueError('Число с ведущими нулями недопустимо')

        #вычисленияФИНАЛЛЛ!!!
        values = []
        ops = []
        for token in processed:
            if token in '+-*/':
                ops.append(token)
            else:
                values.append(float(token))

        i = 0
        while i < len(ops):
            if ops[i] in '*/':
                left = values[i]
                right = values[i+1]
                if ops[i] == '*':
                    result = left * right
                else:
                    if right == 0:
                        raise ZeroDivisionError('Деление на ноль')
                    result = left / right
                values[i] = result
                del values[i+1]
                del ops[i]
            else:
                i += 1

        result = values[0]
        for i, op in enumerate(ops):
            if op == '+':
                result += values[i+1]
            else:
                result -= values[i+1]
        return result


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = Calculator()
    window.show()
    sys.exit(app.exec())