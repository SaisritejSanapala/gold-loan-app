from flask import Flask, render_template, request, send_file
from docxtpl import DocxTemplate
from calculator import calculate

import tempfile
import zipfile
import io

app = Flask(__name__)

TEMPLATE1 = "word_templates/Application template.docx"
TEMPLATE2 = "word_templates/Loan Agreement TEMPLATE.docx"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():

    # Get form data
    context = request.form.to_dict()

    # Calculate derived values
    context = calculate(context)

    # Load templates
    application = DocxTemplate(TEMPLATE1)
    agreement = DocxTemplate(TEMPLATE2)

    # Fill placeholders
    application.render(context)
    agreement.render(context)

    # Create temporary directory
    with tempfile.TemporaryDirectory() as temp_dir:

        application_path = f"{temp_dir}/Application.docx"
        agreement_path = f"{temp_dir}/Loan Agreement.docx"

        # Save generated documents
        application.save(application_path)
        agreement.save(agreement_path)

        # Create ZIP in memory
        memory_file = io.BytesIO()

        with zipfile.ZipFile(
            memory_file,
            "w",
            zipfile.ZIP_DEFLATED
        ) as zipf:

            zipf.write(
                application_path,
                arcname="Application.docx"
            )

            zipf.write(
                agreement_path,
                arcname="Loan Agreement.docx"
            )

        memory_file.seek(0)

        applicant_name = context["applicant_name"].strip()

        filename = applicant_name.replace(" ", "_") + "_GoldLoan.zip"

        return send_file(
            memory_file,
            as_attachment=True,
            download_name=filename,
            mimetype="application/zip"
        )


if __name__ == "__main__":
    app.run(debug=True)