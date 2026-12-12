def calculate(first, operation, second):
    if operation == "+":
        return first + second
    if operation == "-":
        return first - second
    if operation == "*":
        return first * second
    if operation == "/":
        return first / second
    if operation == "%":
        return first % second
    if operation == "//":
        return first // second
    raise ValueError("Неизвестная операция.")


def main():
    while True:
        try:
            first = int(input("Число 1: "))
            operation = input("Операция: ").strip()
            second = int(input("Число 2: "))
            print("=", calculate(first, operation, second))
            print()
        except (EOFError, KeyboardInterrupt):
            break
        except (ValueError, ZeroDivisionError) as error:
            print("Ошибка:", error)


if __name__ == "__main__":
    main()
