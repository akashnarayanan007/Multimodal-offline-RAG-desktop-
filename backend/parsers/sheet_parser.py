import pandas as pd
from pathlib import Path


def parse_sheet(file_path: str):
    """Returns list of (text, metadata) per sheet, with a stats summary
    so the LLM can answer totals/max/trend questions without code execution."""
    ext = Path(file_path).suffix.lower()
    sheets = pd.read_excel(file_path, sheet_name=None) if ext == ".xlsx" else {"data": pd.read_csv(file_path)}

    results = []
    for sheet_name, df in sheets.items():
        numeric_cols = df.select_dtypes(include="number").columns
        summary_lines = [f"Sheet: {sheet_name}", f"Columns: {', '.join(df.columns.astype(str))}", f"Rows: {len(df)}"]
        for col in numeric_cols:
            summary_lines.append(
                f"{col}: sum={df[col].sum():.2f}, max={df[col].max():.2f}, "
                f"min={df[col].min():.2f}, avg={df[col].mean():.2f}"
            )
        summary = "\n".join(summary_lines)
        preview = df.head(50).to_csv(index=False)  # cap rows so chunks stay reasonable
        content = f"{summary}\n\nData Preview:\n{preview}"
        results.append((content, {"sheet_name": sheet_name}))
    return results
