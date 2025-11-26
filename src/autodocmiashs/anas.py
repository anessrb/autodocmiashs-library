def fibonacci(n):
    """Computes the Fibonacci sequence up to the nth term.

Args:
    n: Number of Fibonacci terms to generate.

Returns:
    List of the first n Fibonacci numbers."""
    a, b = 0, 1
    sequence = []
    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b
    return sequence
