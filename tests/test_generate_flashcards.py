import pytest

from app import generate_flashcards


def test_generate_simple_is_pattern():
    text = "Python is a high-level programming language."
    cards = generate_flashcards(text)
    assert len(cards) >= 1
    assert cards[0][0].startswith("What is Python")


def test_generate_are_and_used_for():
    text = "Functions are blocks of code used for reuse. A hammer is a tool used for hitting nails."
    cards = generate_flashcards(text)
    # Should capture both patterns
    assert any("What are" in q for q, _ in cards)
    assert any("used for" in q or "What is a hammer" in q for q, _ in cards)


def test_empty_text():
    assert generate_flashcards("") == []
