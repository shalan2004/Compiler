# Shalan's Compiler

A custom compiler front-end (Lexical Analyzer & Syntax Analyzer) built in Python with a graphical user interface.

## Project Structure

* **`lexer.py`**: The Lexical Analyzer. It reads the raw source code character by character and converts it into a sequence of meaningful `Token` objects (Keywords, Identifiers, Numbers, Operators, Symbols).
* **`parser_logic.py`**: The Syntax Analyzer. It uses a Top-Down Recursive Descent Parsing approach to validate the tokens against the language grammar and builds a Concrete Syntax Tree (Parse Tree).
* **`main.py`**: A desktop GUI built with `tkinter`. It provides a code editor, executes the compiler pipeline, and visually displays the Tokens, Parse Tree, and any syntax or lexical errors.

## Features

* **Lexical Analysis:** Accurately detects keywords, identifiers, numbers, and operators while safely ignoring whitespace. Gracefully catches and reports invalid characters.
* **Syntax Analysis:** Validates procedural language structures including variable declarations, assignments, arithmetic/logic expressions, `IF/ELSE` statements, `WHILE` loops, and function definitions. Enforces standard operator precedence.
* **GUI Environment:** 
  * Built-in code editor with line numbers.
  * Live-updating Token table.
  * Interactive, collapsible Parse Tree viewer.
  * Compact Grammar (CFG) reference panel.
  * Real-time Error reporting panel with highlighting.
  * Quick-load sample codes (Explorer) for immediate testing.

## Language Grammar Supported

The compiler supports a simple procedural language featuring:
* **Data Types:** `INT`, `FLOAT`, `STRING`
* **Variable Assignments:** `:=`
* **Conditional Statements:** `IF (cond) THEN ... ELSE ... ENDIF`
* **Loops:** `WHILE (cond) DO ... ENDWHILE`
* **Functions:** `FUNC name(Params) BEGIN ... RETURN ... END`
* **Math & Logic Operators:** `+`, `-`, `*`, `/`, `>`, `<`, `>=`, `<=`, `==`, `!=`

## How to Run

1. Ensure you have Python 3 installed on your system.
2. Clone or download this project folder.
3. Open your terminal or command prompt, navigate to the project directory, and run:
   ```bash
   python main.py
   ```
4. Write your code in the editor (or select a sample from the left Explorer pane) and click **▶ START ANALYSIS**.

## Limitations

* **Front-end Only**: This project focuses on Lexical and Syntax analysis. It does not generate machine code, nor does it interpret/execute the program.
* **No Semantic Analysis**: Variable scoping (e.g., using a variable before declaring it) and type checking (e.g., assigning a string to an int) are not currently validated.
* **Error Recovery**: The parser stops at the first encountered error rather than finding multiple errors in a single pass.
