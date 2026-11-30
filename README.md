# CS430 - Phishing Detector

This program detects phishing emails using local machine learning.

## Technology Stack

- Python
- Streamlit
- SQLite
- Scikit-learn

## Installation

1. Clone the repository.
2. Create a Python virtual environment.
3. Install the dependencies:

   python -m pip install -r requirements.txt

4. Launch the application:

   python -m streamlit run app.py

## Machine Learning

The application uses a locally trained machine learning
pipeline consisting of TF-IDF vectorization and
Logistic Regression.

No external AI APIs or paid services are required.

### Training Dataset

Phishing Email Detection Dataset:

https://www.kaggle.com/datasets/subhajournal/phishingemails

### Training the Model

1. Download Phishing_Email.csv.
2. Place the file inside the data directory.
3. Run:

   python training/train_model.py

The trained model and evaluation metrics will be saved
inside the models directory.

### Testing the Model

Run:

    python test_classifier.py

### Limitations

The model classifies emails based on text patterns.

It does not verify sender authenticity, inspect
attachments, visit URLs, or guarantee that an email
is safe.

Model evaluation scores are based on the selected
dataset and may not represent real-world performance.