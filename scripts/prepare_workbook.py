"""Create a private working copy from the original 09 assignment and public cells."""

from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
NAME = "09_TelcoChurn_项目任务书.ipynb"


def build_workbook(template, experiments):
    modules = {number: [] for number in range(14)}
    for cell in experiments.cells:
        modules[cell.metadata["module"]].append(cell)

    original_code = [cell for cell in template.cells if cell.cell_type == "code"]
    if len(original_code) != len(modules):
        raise ValueError("Expected the original assignment with modules 0–13.")
    for number, cell in enumerate(original_code):
        if not cell.source.startswith(f"# {number}.") or "TODO" not in cell.source:
            raise ValueError(f"Unexpected template structure in module {number}.")

    cells = []
    for cell in template.cells:
        if cell.cell_type == "markdown":
            cells.append(cell)
            continue
        if cell.cell_type != "code":
            raise ValueError("Unexpected cell type in assignment.")
        number = int(cell.source.split(".", 1)[0].removeprefix("# "))
        # Preserve the instructor's section headings and guidance, not the pass stubs.
        comments = [line for line in cell.source.splitlines() if line.startswith("#")]
        guidance = (
            "\n".join(comments).replace("TODO:", "任务：").replace("TODO ", "任务：")
        )
        block = modules[number]
        if number == 13:
            cells.append(nbformat.v4.new_code_cell(guidance, id=cell.id))
        else:
            first = next(item for item in block if item.cell_type == "code")
            first.source = guidance + "\n" + first.source
            first.id = cell.id
            if number == 0:
                first.source += (
                    '\nplt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", '
                    '"SimHei", "Microsoft YaHei", "DejaVu Sans"]'
                    '\nplt.rcParams["axes.unicode_minus"] = False'
                )
        cells.extend(block)

    template.cells = cells
    nbformat.validate(template)
    return template


def main():
    destination = ROOT / "work" / NAME
    if destination.exists():
        raise FileExistsError(
            "Working copy already exists. Back it up before rebuilding."
        )
    template = nbformat.read(ROOT / "references" / NAME, as_version=4)
    experiments = nbformat.read(ROOT / "TelcoChurn.ipynb", as_version=4)
    workbook = build_workbook(template, experiments)
    destination.parent.mkdir(exist_ok=True)
    with destination.open("x", encoding="utf-8") as output:
        nbformat.write(workbook, output)
    print("Created local working copy in work/; fill in the original answer sections.")


if __name__ == "__main__":
    main()
