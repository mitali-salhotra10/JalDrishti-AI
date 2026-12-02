with open('scripts/build_academic_report_docx.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False
for i, line in enumerate(lines):
    if 'def style_table(table, col_widths, headers, data, align_cols=None):' in line:
        new_lines.append('    def style_table(table, col_widths, headers, align_cols=None):\n')
        continue
    if '# Data Rows' in line:
        skip = True
    if '# Table borders: thin slate borders' in line:
        skip = False
    if not skip:
        new_lines.append(line)

with open('scripts/build_academic_report_docx.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Updated build_academic_report_docx.py successfully!")
