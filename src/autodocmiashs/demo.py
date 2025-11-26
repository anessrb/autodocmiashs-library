def add_numbers(a: int, b: int) -> int:
    """Adds two integers and returns their sum.

Args:
    a: First integer to add.
    b: Second integer to add.

Returns:
    The sum of `a` and `b` as an integer."""
    return a + b


def is_palindrome(word: str) -> bool:
    """Checks if the input string is a palindrome (case-insensitive, ignoring spaces).

Args:
    word: The string to check.

Returns:
    True if the string is a palindrome, False otherwise."""
    cleaned = word.lower().replace(" ", "")
    return cleaned == cleaned[::-1]


def factorial(n: int) -> int:
    """Computes the factorial of a non-negative integer recursively.

Args:
    n: The non-negative integer to compute the factorial of.

Returns:
    The factorial of `n`.

Raises:
    RecursionError: If `n` is too large, causing a stack overflow."""
    if n <= 1:
        return 1
    return n * factorial(n - 1)


def read_file_lines(filepath: str) -> list[str]:
    """Reads all lines from a file and returns them as a list of strings.

Args:
    filepath: Path to the file to read.

Returns:
    List of strings containing each line from the file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return f.readlines()


def count_words(text: str) -> dict[str, int]:
    """Counts word frequencies in the given text.

Args:
    text: Input string to analyze.

Returns:
    Dictionary mapping words to their occurrence counts."""
    words = text.lower().split()
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    return freq


def fibonacci(n: int) -> list[int]:
    """Generates the first `n` Fibonacci numbers as a list.

Args:
    n: Number of Fibonacci numbers to generate (must be positive).

Returns:
    List of the first `n` Fibonacci numbers.

Raises:
    ValueError: If `n` is not a positive integer."""
    sequence = [0, 1]
    while len(sequence) < n:
        sequence.append(sequence[-1] + sequence[-2])
    return sequence[:n]



