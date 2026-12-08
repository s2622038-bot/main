import math
import flet as ft


# ボタンのベースクラス
class CalcButton(ft.Button):

  def __init__(self, text, button_clicked, expand=1):
    super().__init__()
    self.content = text 
    self.text = text
    self.expand = expand
    self.on_click = button_clicked
    self.data = text
    self.height = 48


# 数字ボタン（濃いグレー）
class DigitButton(CalcButton):

  def __init__(self, text, button_clicked, expand=1):
    super().__init__(text, button_clicked, expand)
    self.bgcolor = ft.Colors.WHITE_24
    self.color = ft.Colors.WHITE


# 四則演算ボタン（オレンジ）
class ActionButton(CalcButton):

  def __init__(self, text, button_clicked):
    super().__init__(text, button_clicked)
    self.bgcolor = ft.Colors.ORANGE
    self.color = ft.Colors.WHITE


# AC / +/- / % ボタン（明るいグレー）
class ExtraActionButton(CalcButton):

  def __init__(self, text, button_clicked):
    super().__init__(text, button_clicked)
    self.bgcolor = ft.Colors.BLUE_GREY_100
    self.color = ft.Colors.BLACK


# 科学計算用ボタン（ダークグレー）
class ScienceButton(CalcButton):

  def __init__(self, text, button_clicked):
    super().__init__(text, button_clicked)
    self.bgcolor = ft.Colors.GREY_900
    self.color = ft.Colors.WHITE


class CalculatorApp(ft.Container):

  def __init__(self):
    super().__init__()
    self.reset()
    self.is_rad = False  # False: 度数法(Deg), True: ラジアン(Rad)

    self.mode_text = ft.Text(value="Deg", color=ft.Colors.WHITE_54, size=14)
    self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=40)

    self.width = 680
    self.bgcolor = ft.Colors.BLACK
    self.border_radius = ft.border_radius.all(20)
    self.padding = 20

    # 左側（科学計算3列）＋ 右側（標準電卓4列）＝ 計7列の横向き関数電卓レイアウト
    self.content = ft.Column(
        controls=[
            # 上部ディスプレイ（左上にDeg/Rad表示、右上に計算結果）
            ft.Row(
                controls=[self.mode_text, self.result],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            # 1行目
            ft.Row(
                controls=[
                    ScienceButton(
                        text="x²", button_clicked=self.button_clicked
                    ),
                    ScienceButton(
                        text="x³", button_clicked=self.button_clicked
                    ),
                    ScienceButton(
                        text="xʸ", button_clicked=self.button_clicked
                    ),
                    ExtraActionButton(
                        text="AC", button_clicked=self.button_clicked
                    ),
                    ExtraActionButton(
                        text="+/-", button_clicked=self.button_clicked
                    ),
                    ExtraActionButton(
                        text="%", button_clicked=self.button_clicked
                    ),
                    ActionButton(text="/", button_clicked=self.button_clicked),
                ]
            ),
            # 2行目
            ft.Row(
                controls=[
                    ScienceButton(
                        text="√", button_clicked=self.button_clicked
                    ),
                    ScienceButton(
                        text="10ˣ", button_clicked=self.button_clicked
                    ),
                    ScienceButton(
                        text="eˣ", button_clicked=self.button_clicked
                    ),
                    DigitButton(text="7", button_clicked=self.button_clicked),
                    DigitButton(text="8", button_clicked=self.button_clicked),
                    DigitButton(text="9", button_clicked=self.button_clicked),
                    ActionButton(text="*", button_clicked=self.button_clicked),
                ]
            ),
            # 3行目
            ft.Row(
                controls=[
                    ScienceButton(
                        text="ln", button_clicked=self.button_clicked
                    ),
                    ScienceButton(
                        text="log₁₀", button_clicked=self.button_clicked
                    ),
                    ScienceButton(
                        text="x!", button_clicked=self.button_clicked
                    ),
                    DigitButton(text="4", button_clicked=self.button_clicked),
                    DigitButton(text="5", button_clicked=self.button_clicked),
                    DigitButton(text="6", button_clicked=self.button_clicked),
                    ActionButton(text="-", button_clicked=self.button_clicked),
                ]
            ),
            # 4行目
            ft.Row(
                controls=[
                    ScienceButton(
                        text="sin", button_clicked=self.button_clicked
                    ),
                    ScienceButton(
                        text="cos", button_clicked=self.button_clicked
                    ),
                    ScienceButton(
                        text="tan", button_clicked=self.button_clicked
                    ),
                    DigitButton(text="1", button_clicked=self.button_clicked),
                    DigitButton(text="2", button_clicked=self.button_clicked),
                    DigitButton(text="3", button_clicked=self.button_clicked),
                    ActionButton(text="+", button_clicked=self.button_clicked),
                ]
            ),
            # 5行目
            ft.Row(
                controls=[
                    ScienceButton(
                        text="Rad", button_clicked=self.button_clicked
                    ),
                    ScienceButton(text="π", button_clicked=self.button_clicked),
                    ScienceButton(text="e", button_clicked=self.button_clicked),
                    DigitButton(
                        text="0", expand=2, button_clicked=self.button_clicked
                    ),
                    DigitButton(text=".", button_clicked=self.button_clicked),
                    ActionButton(text="=", button_clicked=self.button_clicked),
                ]
            ),
        ]
    )

  def button_clicked(self, e):
    data = e.control.data

    # Rad / Deg 切り替えボタン
    if data in ("Rad", "Deg"):
      self.is_rad = not self.is_rad
      self.mode_text.value = "Rad" if self.is_rad else "Deg"
      e.control.text = "Deg" if self.is_rad else "Rad"
      e.control.data = "Deg" if self.is_rad else "Rad"
      self.update()
      return

    if self.result.value == "Error" or data == "AC":
      self.result.value = "0"
      self.reset()

    elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
      if self.result.value == "0" or self.new_operand:
        if data == ".":
          self.result.value = "0."
        else:
          self.result.value = data
        self.new_operand = False
      else:
        if data == "." and "." in self.result.value:
          return
        self.result.value = self.result.value + data

    # 二項演算子（四則演算 ＋ 累乗 xʸ）
    elif data in ("+", "-", "*", "/", "xʸ"):
      self.result.value = str(
          self.calculate(
              self.operand1, float(self.result.value), self.operator
          )
      )
      self.operator = data
      if self.result.value == "Error":
        self.operand1 = 0
      else:
        self.operand1 = float(self.result.value)
      self.new_operand = True

    elif data == "=":
      self.result.value = str(
          self.calculate(
              self.operand1, float(self.result.value), self.operator
          )
      )
      self.reset()

    elif data == "%":
      self.result.value = str(self.format_number(float(self.result.value) / 100))
      self.reset()

    elif data == "+/-":
      val = float(self.result.value)
      if val > 0:
        self.result.value = "-" + str(self.result.value)
      elif val < 0:
        self.result.value = str(self.format_number(abs(val)))

    # 定数（π, e）
    elif data == "π":
      self.result.value = str(self.format_number(round(math.pi, 10)))
      self.new_operand = True

    elif data == "e":
      self.result.value = str(self.format_number(round(math.e, 10)))
      self.new_operand = True

    # 単項の科学計算関数（三角関数・指数・対数・階乗・平方根）
    elif data in (
        "x²",
        "x³",
        "√",
        "10ˣ",
        "eˣ",
        "ln",
        "log₁₀",
        "x!",
        "sin",
        "cos",
        "tan",
    ):
      try:
        val = float(self.result.value)
        if data == "x²":
          res = val**2
        elif data == "x³":
          res = val**3
        elif data == "√":
          if val < 0:
            raise ValueError
          res = math.sqrt(val)
        elif data == "10ˣ":
          res = 10**val
        elif data == "eˣ":
          res = math.exp(val)
        elif data == "ln":
          if val <= 0:
            raise ValueError
          res = math.log(val)
        elif data == "log₁₀":
          if val <= 0:
            raise ValueError
          res = math.log10(val)
        elif data == "x!":
          if val < 0 or not val.is_integer():
            raise ValueError
          res = math.factorial(int(val))
        elif data == "sin":
          angle = val if self.is_rad else math.radians(val)
          res = math.sin(angle)
        elif data == "cos":
          angle = val if self.is_rad else math.radians(val)
          res = math.cos(angle)
        elif data == "tan":
          # 90度や270度などtanが発散する値の簡易チェック
          if not self.is_rad and val % 180 == 90:
            raise ValueError
          angle = val if self.is_rad else math.radians(val)
          res = math.tan(angle)

        self.result.value = str(self.format_number(round(res, 10)))
        self.new_operand = True
      except (ValueError, OverflowError):
        self.result.value = "Error"
        self.reset()

    self.update()

  def format_number(self, num):
    if num % 1 == 0:
      return int(num)
    else:
      return num

  def calculate(self, operand1, operand2, operator):
    try:
      if operator == "+":
        return self.format_number(round(operand1 + operand2, 10))
      elif operator == "-":
        return self.format_number(round(operand1 - operand2, 10))
      elif operator == "*":
        return self.format_number(round(operand1 * operand2, 10))
      elif operator == "/":
        if operand2 == 0:
          return "Error"
        return self.format_number(round(operand1 / operand2, 10))
      elif operator == "xʸ":
        return self.format_number(round(operand1**operand2, 10))
    except OverflowError:
      return "Error"

  def reset(self):
    self.operator = "+"
    self.operand1 = 0
    self.new_operand = True


def main(page: ft.Page):
  page.title = "科学計算電卓"
  page.window.width = 720
  page.window.height = 420
  calc = CalculatorApp()
  page.add(calc)


ft.run(main)