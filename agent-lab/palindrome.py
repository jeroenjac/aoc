def is_palindrome(s):
    return s == s[::-1]


def main():
    for word in ("lepel", "racecar", "python", ""):
        print(f"{word!r} -> {is_palindrome(word)}")


if __name__ == "__main__":
    main()
