def reverse_string(s):
    """Reverses the input string by concatenating characters in reverse order.

Args:
    s: The string to be reversed.

Returns:
    The reversed string."""
    result = ""
    for char in s:
        result = char + result
    return result
