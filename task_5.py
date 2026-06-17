class XMLNode:
    def __init__(self, tag, attributes=None, children=None, text=""):
        self.tag = tag
        self.attributes = attributes or {}
        self.children = children or []
        self.text = text

    def __repr__(self):
        return f"XMLNode(tag='{self.tag}', text='{self.text}', children={len(self.children)})"


class XMLValidationError(Exception):
    def __init__(self, message, line=None, col=None):
        if line is not None and col is not None:
            super().__init__(f"{message} at line {line}, column {col}")
        else:
            super().__init__(message)
        self.line = line
        self.col = col


def escape_xml(text):
    return (text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&apos;"))


def unescape_xml(text):
    return (text
            .replace("&apos;", "'")
            .replace("&quot;", '"')
            .replace("&gt;", ">")
            .replace("&lt;", "<")
            .replace("&amp;", "&"))


def serialize_attrs(attrs):
    result = []
    for key, value in attrs.items():
        result.append(f'{key}="{escape_xml(str(value))}"')
    return " ".join(result)


def serialize(node):
    attrs = serialize_attrs(node.attributes)
    
    if not node.text and not node.children:
        if attrs:
            return f"<{node.tag} {attrs}/>"
        return f"<{node.tag}/>"
    
    open_tag = f"<{node.tag} {attrs}>" if attrs else f"<{node.tag}>"
    content = escape_xml(node.text) if node.text else ""
    
    for child in node.children:
        content += serialize(child)
    
    return f"{open_tag}{content}</{node.tag}>"


class XMLParser:
    def __init__(self, xml):
        self.xml = xml
        self.pos = 0
        self.line = 1
        self.col = 1
    
    def advance(self):
        if self.pos < len(self.xml):
            if self.xml[self.pos] == "\n":
                self.line += 1
                self.col = 1
            else:
                self.col += 1
            self.pos += 1
    
    def skip_whitespace(self):
        while self.pos < len(self.xml) and self.xml[self.pos] in " \t\r\n":
            self.advance()
    
    def read_name(self):
        start = self.pos
        while (self.pos < len(self.xml) and 
               (self.xml[self.pos].isalnum() or self.xml[self.pos] in "_-.:")):
            self.advance()
        if self.pos == start:
            raise XMLValidationError("Expected name", self.line, self.col)
        return self.xml[start:self.pos]
    
    def read_until(self, chars):
        start = self.pos
        while self.pos < len(self.xml) and self.xml[self.pos] not in chars:
            self.advance()
        return self.xml[start:self.pos]
    
    def parse_attributes(self):
        attributes = {}
        
        while self.pos < len(self.xml):
            self.skip_whitespace()
            
            if self.pos >= len(self.xml):
                raise XMLValidationError("Unexpected end of tag", self.line, self.col)
            
            if self.xml[self.pos] in "/>":
                return attributes
            
            name = self.read_name()
            
            self.skip_whitespace()
            
            if self.pos >= len(self.xml) or self.xml[self.pos] != "=":
                raise XMLValidationError(
                    f"Expected '=' after attribute '{name}'", 
                    self.line, 
                    self.col
                )
            
            self.advance()
            self.skip_whitespace()
            
            if self.pos >= len(self.xml) or self.xml[self.pos] not in "\"'":
                raise XMLValidationError(
                    "Expected quoted attribute value", 
                    self.line, 
                    self.col
                )
            
            quote = self.xml[self.pos]
            self.advance()
            
            value = self.read_until(quote)
            
            if self.pos >= len(self.xml):
                raise XMLValidationError(
                    "Unterminated attribute value", 
                    self.line, 
                    self.col
                )
            
            self.advance()
            attributes[name] = value
        
        return attributes
    
    def parse_element(self):
        if self.pos >= len(self.xml) or self.xml[self.pos] != "<":
            raise XMLValidationError("Expected '<'", self.line, self.col)
        
        start_line = self.line
        start_col = self.col
        self.advance()
        
        if self.pos >= len(self.xml):
            raise XMLValidationError("Unexpected end of document", self.line, self.col)
        
        if self.xml[self.pos] == "/":
            raise XMLValidationError(
                "Unexpected closing tag", 
                self.line, 
                self.col
            )
        
        if self.xml[self.pos] in "!?":
            self.read_until(">")
            if self.pos < len(self.xml):
                self.advance()
            return None
        
        tag = self.read_name()
        attributes = self.parse_attributes()
        self.skip_whitespace()
        
        if self.pos >= len(self.xml):
            raise XMLValidationError(
                f"Unterminated tag <{tag}>", 
                start_line, 
                start_col
            )
        
        if self.xml[self.pos] == "/":
            self.advance()
            if self.pos >= len(self.xml) or self.xml[self.pos] != ">":
                raise XMLValidationError("Expected '>'", self.line, self.col)
            self.advance()
            return XMLNode(tag, attributes)
        
        if self.xml[self.pos] != ">":
            raise XMLValidationError("Expected '>'", self.line, self.col)
        
        self.advance()
        
        node = XMLNode(tag, attributes)
        text_buffer = ""
        
        while self.pos < len(self.xml):
            if self.xml[self.pos] == "<":
                if text_buffer.strip():
                    node.text = unescape_xml(text_buffer.strip())
                    text_buffer = ""
                
                if (self.pos + 1 < len(self.xml) and 
                    self.xml[self.pos + 1] == "/"):
                    
                    self.advance()
                    self.advance()
                    
                    close_tag = self.read_name()
                    self.skip_whitespace()
                    
                    if self.pos >= len(self.xml) or self.xml[self.pos] != ">":
                        raise XMLValidationError("Expected '>'", self.line, self.col)
                    
                    self.advance()
                    
                    if close_tag != tag:
                        raise XMLValidationError(
                            f"Mismatched tags: <{tag}> and </{close_tag}>",
                            self.line,
                            self.col
                        )
                    
                    return node
                else:
                    child = self.parse_element()
                    if child is not None:
                        node.children.append(child)
            else:
                text_buffer += self.xml[self.pos]
                self.advance()
        
        raise XMLValidationError(
            f"Unclosed tag <{tag}>", 
            start_line, 
            start_col
        )
    
    def parse(self):
        self.skip_whitespace()
        
        if self.pos >= len(self.xml):
            raise XMLValidationError("Empty document", self.line, self.col)
        
        root = self.parse_element()
        
        if root is None:
            raise XMLValidationError("No root element found", self.line, self.col)
        
        self.skip_whitespace()
        
        if self.pos < len(self.xml):
            raise XMLValidationError(
                "Content after root element", 
                self.line, 
                self.col
            )
        
        return root


def parse(xml_string):
    parser = XMLParser(xml_string)
    return parser.parse()


def validate_xml(xml):
    try:
        parse(xml)
        return True, "XML is valid"
    except XMLValidationError as e:
        return False, str(e)


def process_xml_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    print(f"\n{'='*70}")
    print(f"Файл: {filepath}")
    print(f"{'='*70}")
    
    print("\n--- Валидация ---")
    is_valid, message = validate_xml(content)
    if is_valid:
        print(f"✓ {message}")
    else:
        print(f"✗ {message}")
        return
    
    print("\n--- Десериализация ---")
    root = parse(content)
    print(f"Корневой элемент: <{root.tag}>")
    print(f"Атрибуты: {root.attributes}")
    print(f"Текст: {root.text}")
    print(f"Количество дочерних элементов: {len(root.children)}")
    
    if root.children:
        print("\nДочерние элементы:")
        for i, child in enumerate(root.children):
            print(f"  [{i}] <{child.tag}>: {child.text}")
            if child.attributes:
                print(f"       Атрибуты: {child.attributes}")
            if child.children:
                print(f"       Дочерних элементов: {len(child.children)}")
    
    print("\n--- Сериализация ---")
    serialized = serialize(root)
    print(serialized)
    
    print("\n--- Проверка целостности ---")
    reparsed = parse(serialized)
    reserialized = serialize(reparsed)
    if serialized == reserialized:
        print("✓ Сериализация/десериализация работает корректно")
    else:
        print("✗ Обнаружены расхождения")


def main():
    test_files = [
        "test_objects-master/test_1.xml",
        "test_objects-master/test_2.xml",
        "test_objects-master/test_3.xml",
        "test_objects-master/test_4.xml",
        "test_objects-master/test_5.xml",
        "test_objects-master/test_6.xml",
        "test_objects-master/test_7.xml",
    ]
    
    for filepath in test_files:
        try:
            process_xml_file(filepath)
        except FileNotFoundError:
            print(f"\nФайл {filepath} не найден")
        except Exception as e:
            print(f"\nОшибка при обработке {filepath}: {e}")


if __name__ == "__main__":
    main()