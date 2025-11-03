def generate_wordlist(company_name, max_number=9999):
    """
    Generate a wordlist with company name + numbers (0-max_number)
    with capitalization variations
    """
    wordlist = []

    # Create capitalization variations
    variations = [
        company_name.lower(),           # amazon
        company_name.upper(),           # AMAZON
        company_name.capitalize(),      # Amazon
    ]

    # Generate combinations
    for variation in variations:
        for num in range(max_number + 1):
            wordlist.append(f"{variation}{num}")

    return wordlist


def save_wordlist(wordlist, filename="wordlist.txt"):
    """Save the wordlist to a file"""
    with open(filename, 'w') as f:
        for word in wordlist:
            f.write(word + '\n')
    print(f"Wordlist saved to {filename}")
    print(f"Total entries: {len(wordlist)}")


# Main program
if __name__ == "__main__":
    company = input("Enter company name: ")

    print("Generating wordlist...")
    words = generate_wordlist(company)

    save_wordlist(words)

    # Show first 10 entries as preview
    print("\nFirst 10 entries:")
    for word in words[:10]:
        print(f"  {word}")
