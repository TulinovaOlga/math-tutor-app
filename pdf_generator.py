import subprocess
import tempfile
import shutil
from pathlib import Path


def generate_variant_pdf(tasks, title="Контрольная работа", student_name="", show_answers=False):
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    latex_content = "\\documentclass[12pt]{article}\n"
    latex_content += "\\usepackage[utf8]{inputenc}\n"
    latex_content += "\\usepackage[T2A]{fontenc}\n"
    latex_content += "\\usepackage[russian]{babel}\n"
    latex_content += "\\usepackage{amsmath, amssymb}\n"
    latex_content += "\\usepackage{geometry}\n"
    latex_content += "\\usepackage{enumitem}\n"
    latex_content += "\\geometry{margin=2cm}\n"
    latex_content += "\\begin{document}\n"
    latex_content += "\\begin{center}\\Large\\textbf{" + title + "}\\end{center}\n"
    latex_content += "\\vspace{0.5cm}\n"
    latex_content += "\\begin{enumerate}[itemsep=12pt]\n"

    for task in tasks:
        latex_content += "\\item " + task.task_text + "\n"
        if task.formula:
            latex_content += "$$ " + task.formula + " $$\n"
        latex_content += "\\vspace{1.5cm}\n"

    latex_content += "\\end{enumerate}\n"
    latex_content += "\\end{document}\n"

    with tempfile.TemporaryDirectory() as tmpdir:
        tex_file = Path(tmpdir) / "variant.tex"
        tex_file.write_text(latex_content, encoding="utf-8")

        subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", str(tex_file)],
            capture_output=True,
            cwd=tmpdir
        )

        pdf_file = Path(tmpdir) / "variant.pdf"

        if pdf_file.exists():
            output_path = output_dir / "variant.pdf"
            shutil.copy(pdf_file, output_path)
            return str(output_path)
        else:
            raise RuntimeError("pdflatex failed")