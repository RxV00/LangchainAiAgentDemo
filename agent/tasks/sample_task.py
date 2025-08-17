"""Sample task implementation."""

def reverse_words(text: str) -> str:
    """
    Reverse the order of words in a string.
    
    Args:
        text: Input string with words separated by spaces
        
    Returns:
        String with words in reverse order
    """
    if not text:
        return ""
    
    # Split words, filter empty strings, reverse, and join
    words = [word for word in text.split() if word]
    return " ".join(reversed(words))