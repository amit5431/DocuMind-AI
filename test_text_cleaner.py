
from src.ingestion.text_cleaner import clean_text


def main():

    raw_text = """
    Artificial Intelligence     is a field of Computer Science.


    Machine Learning       is a subset of AI.


    Deep Learning uses Neural Networks.
    """

    cleaned_text = clean_text(raw_text)

    print("Original Text:")
    print(raw_text)

    print("\nCleaned Text:")
    print(cleaned_text)

    print("\nText cleaning successful!")


if __name__ == "__main__":
    main()
