from datasets import load_dataset


dataset = load_dataset("Pablinho/movies-dataset",split="train")

# Save directly as a CSV file
dataset.to_csv("movie_dataset.csv")

