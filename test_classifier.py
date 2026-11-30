from core.classifier import (
    analyze_email,
    model_exists,
    get_model_metrics
)


def test_classifier():

    if not model_exists():
        print("Model not found. Train the model first.")
        return

    examples = [
        {
            "subject": "Urgent account verification",
            "body": (
                "Your account will be suspended. "
                "Verify your password immediately "
                "to restore your access."
            )
        },
        {
            "subject": "Team meeting tomorrow",
            "body": (
                "Hello everyone, our regular team "
                "meeting will be tomorrow at 10 AM. "
                "Please bring your project updates."
            )
        },
        {
            "subject": "Assignment reminder",
            "body": (
                "This is a reminder that your "
                "course assignment is due Friday. "
                "Please submit it through the "
                "course portal."
            )
        }
    ]

    print("Testing phishing email classifier")
    print("=" * 50)

    for email in examples:

        result = analyze_email(
            email["subject"],
            email["body"]
        )

        assert result["prediction"] in (
            "Phishing",
            "Legitimate"
        )

        assert 0 <= result["confidence"] <= 1

        print(f'\nSubject: {email["subject"]}')

        print(
            f'Prediction: {result["prediction"]}'
        )

        print(
            f'Confidence: {result["confidence"]:.2%}'
        )

        print(
            "Phishing probability: "
            f'{result["phishing_probability"]:.2%}'
        )

        print("-" * 50)

    # Test empty email handling
    try:
        analyze_email("", "")
    except ValueError:
        print("\nPASS: Empty email validation")
    else:
        raise AssertionError(
            "Empty email should not be accepted."
        )

    metrics = get_model_metrics()

    if metrics:

        print("\nSaved Model Metrics")

        print(
            f'Accuracy: {metrics["accuracy"]:.2%}'
        )

        print(
            f'Precision: {metrics["precision"]:.2%}'
        )

        print(
            f'Recall: {metrics["recall"]:.2%}'
        )

        print(
            f'F1 Score: {metrics["f1_score"]:.2%}'
        )


if __name__ == "__main__":
    test_classifier()