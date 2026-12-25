
from pathlib import Path

from scripts.profile_dataset import profile_dataset
from scripts.clean_dataset import clean_dataset
from scripts.business_analysis import analyze_business_data
from scripts.business_qa import answer_business_question
from scripts.business_report import generate_business_report


def run_analysis(
    input_file: str | Path,
    clean: bool = False,
    clean_output_file: str | Path | None = None,
    report_format: str = "markdown",
    question: str | None = None,
) -> dict:
    """
    Run the complete dataset analysis workflow.

    Workflow:
    1. Profile the original dataset.
    2. Optionally clean and save a separate copy.
    3. Analyze the selected dataset.
    4. Optionally answer a business question.
    5. Generate a business report.

    The original dataset is never modified.
    """

    source_path = Path(input_file)

    # Step 1: Profile the original dataset.
    original_profile = profile_dataset(source_path)

    selected_file = source_path
    cleaning_result = None

    # Step 2: Optionally clean the dataset.
    if clean:
        if clean_output_file is None:
            raise ValueError(
                "clean_output_file is required when clean=True."
            )

        output_path = Path(clean_output_file)

        if output_path.exists():
            raise FileExistsError(
                f"Cleaning output already exists: {output_path}"
            )

        cleaning_result = clean_dataset(
            source_path,
            output_path,
        )

        selected_file = output_path

        # Profile the cleaned dataset for the final report.
        profile = profile_dataset(selected_file)

    else:
        profile = original_profile

    # Step 3: Perform business analysis.
    analysis = analyze_business_data(selected_file)

    # Step 4: Optionally answer a business question.
    qa_result = None

    if question is not None:
        qa_result = answer_business_question(
            question,
            analysis,
        )

    # Step 5: Generate the business report.
    report = generate_business_report(
        profile,
        analysis,
        output_format=report_format,
    )

    return {
        "status": "success",
        "input_file": str(source_path),
        "analyzed_file": str(selected_file),
        "original_profile": original_profile,
        "profile": profile,
        "cleaning": cleaning_result,
        "analysis": analysis,
        "qa": qa_result,
        "report": report,
    }
