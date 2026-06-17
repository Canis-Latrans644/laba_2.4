class JSONParseError(Exception):
    def __init__(self, message, line):
        self.message = message
        self.line = line
        super().__init__(f"Строка {line}: {message}")


class JSONParser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.line = 1

    def current(self):
        if self.pos >= len(self.text):
            return None
        return self.text[self.pos]

    def advance(self):
        if self.current() == '\n':
            self.line += 1
        self.pos += 1

    def skip_spaces(self):
        while self.current() and self.current() in " \t\r\n":
            self.advance()

    def parse(self):
        self.skip_spaces()
        value = self.parse_value()
        self.skip_spaces()

        if self.current() is not None:
            raise JSONParseError("Лишние символы после JSON", self.line)

        return value

    def parse_value(self):
        self.skip_spaces()

        ch = self.current()

        if ch == '{':
            return self.parse_object()

        if ch == '[':
            return self.parse_array()

        if ch == '"':
            return self.parse_string()

        if ch == '-' or (ch and ch.isdigit()):
            return self.parse_number()

        if self.text.startswith("true", self.pos):
            self.pos += 4
            return True

        if self.text.startswith("false", self.pos):
            self.pos += 5
            return False

        if self.text.startswith("null", self.pos):
            self.pos += 4
            return None

        raise JSONParseError("Некорректное значение", self.line)

    def parse_string(self):
        self.advance()

        result = ""

        while self.current() != '"':
            if self.current() is None:
                raise JSONParseError("Незакрытая строка", self.line)

            result += self.current()
            self.advance()

        self.advance()
        return result

    def parse_number(self):
        start = self.pos

        if self.current() == '-':
            self.advance()

        while self.current() and self.current().isdigit():
            self.advance()

        if self.current() == '.':
            self.advance()

            while self.current() and self.current().isdigit():
                self.advance()

            return float(self.text[start:self.pos])

        return int(self.text[start:self.pos])

    def parse_array(self):
        arr = []

        self.advance()
        self.skip_spaces()

        if self.current() == ']':
            self.advance()
            return arr

        while True:
            arr.append(self.parse_value())

            self.skip_spaces()

            if self.current() == ']':
                self.advance()
                return arr

            if self.current() != ',':
                raise JSONParseError("Ожидалась ','", self.line)

            self.advance()

    def parse_object(self):
        obj = {}

        self.advance()
        self.skip_spaces()

        if self.current() == '}':
            self.advance()
            return obj

        while True:
            self.skip_spaces()

            if self.current() != '"':
                raise JSONParseError(
                    "Ключ должен быть строкой",
                    self.line
                )

            key = self.parse_string()

            self.skip_spaces()

            if self.current() != ':':
                raise JSONParseError(
                    "Ожидался ':'",
                    self.line
                )

            self.advance()

            value = self.parse_value()

            obj[key] = value

            self.skip_spaces()

            if self.current() == '}':
                self.advance()
                return obj

            if self.current() != ',':
                raise JSONParseError(
                    "Ожидалась ','",
                    self.line
                )

            self.advance()


def deserialize(text):
    parser = JSONParser(text)
    return parser.parse()


def serialize(obj):
    if obj is None:
        return "null"

    if isinstance(obj, bool):
        return "true" if obj else "false"

    if isinstance(obj, (int, float)):
        return str(obj)

    if isinstance(obj, str):
        return '"' + obj.replace('"', '\\"') + '"'

    if isinstance(obj, list):
        return "[" + ",".join(
            serialize(x) for x in obj
        ) + "]"

    if isinstance(obj, dict):
        items = []

        for k, v in obj.items():
            items.append(
                serialize(str(k))
                + ":"
                + serialize(v)
            )

        return "{" + ",".join(items) + "}"

    raise TypeError("Неподдерживаемый тип")


def pretty_print(obj, indent=4, level=0):
    space = " " * (indent * level)

    if isinstance(obj, dict):
        result = "{\n"

        pairs = []

        for k, v in obj.items():
            pairs.append(
                " " * (indent * (level + 1))
                + f'"{k}": '
                + pretty_print(v, indent, level + 1)
            )

        result += ",\n".join(pairs)
        result += "\n" + space + "}"

        return result

    if isinstance(obj, list):
        result = "[\n"

        elems = []

        for item in obj:
            elems.append(
                " " * (indent * (level + 1))
                + pretty_print(item, indent, level + 1)
            )

        result += ",\n".join(elems)
        result += "\n" + space + "]"

        return result

    return serialize(obj)


def validate_json(text):
    try:
        deserialize(text)
        return True, None

    except JSONParseError as e:
        return False, e.line

with open('test_objects-master/test_9.json','r')as r:
    popa=r.read()

qwerty = deserialize (popa)
print (pretty_print (qwerty))
