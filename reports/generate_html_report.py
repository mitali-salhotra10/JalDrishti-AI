import re
from pathlib import Path
import markdown_it

def main():
    md_path = Path(r"C:\Users\MITALI SALHOTRA\OneDrive\Desktop\JalDrishti\reports\JALDRISHTI_BMU_MAJOR_PROJECT_REPORT.md")
    html_path = Path(r"C:\Users\MITALI SALHOTRA\OneDrive\Desktop\JalDrishti\reports\JALDRISHTI_BMU_MAJOR_PROJECT_REPORT.html")

    content = md_path.read_text(encoding="utf-8")

    # Extract mermaid blocks to placeholders so markdown parser doesn't mangle them
    mermaid_blocks = []
    def replace_mermaid(match):
        idx = len(mermaid_blocks)
        code = match.group(1).strip()
        mermaid_blocks.append(code)
        return f"___MERMAID_BLOCK_{idx}___"

    content_clean = re.sub(r"```mermaid\s*\n(.*?)\n```", replace_mermaid, content, flags=re.DOTALL)

    # Enable tables without linkify dependency
    md = markdown_it.MarkdownIt().enable("table")
    html_body = md.render(content_clean)

    # Restore mermaid blocks as valid Mermaid container elements
    for idx, code in enumerate(mermaid_blocks):
        placeholder = f"<p>___MERMAID_BLOCK_{idx}___</p>"
        if placeholder not in html_body:
            placeholder = f"___MERMAID_BLOCK_{idx}___"
        mermaid_html = f'<div class="mermaid-container"><pre class="mermaid">\n{code}\n</pre></div>'
        html_body = html_body.replace(placeholder, mermaid_html)

    template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JalDrishti-AI: Major Project Report (BMU CSE Format)</title>
    <!-- MathJax for LaTeX Equations -->
    <script>
    window.MathJax = {{
      tex: {{
        inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
        displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']]
      }},
      svg: {{ fontCache: 'global' }}
    }};
    </script>
    <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    <!-- Mermaid.js for Vector Flowcharts & Diagrams -->
    <script type="module">
      import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
      mermaid.initialize({{ 
        startOnLoad: true, 
        theme: 'neutral',
        flowchart: {{ useMaxWidth: true, htmlLabels: true, curve: 'basis' }}
      }});
    </script>
    <style>
        @page {{
            size: A4;
            margin: 25mm 20mm 20mm 25mm; /* Standard university margins */
            @bottom-right {{
                content: counter(page);
            }}
        }}
        body {{
            font-family: 'Times New Roman', Times, Georgia, serif;
            font-size: 12pt;
            line-height: 1.5;
            color: #111111;
            background-color: #f7f9fa;
            margin: 0;
            padding: 0;
        }}
        .report-page {{
            max-width: 850px;
            margin: 30px auto;
            background: #ffffff;
            padding: 40px 55px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.08);
            border: 1px solid #e1e4e8;
            border-radius: 4px;
        }}
        .print-toolbar {{
            position: sticky;
            top: 0;
            background: #256D68;
            color: #ffffff;
            padding: 12px 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
            z-index: 1000;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            font-size: 14px;
        }}
        .print-btn {{
            background: #ffffff;
            color: #256D68;
            border: none;
            padding: 8px 18px;
            font-weight: 600;
            font-size: 14px;
            border-radius: 4px;
            cursor: pointer;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: all 0.2s ease;
        }}
        .print-btn:hover {{
            background: #e6f4f2;
            transform: translateY(-1px);
        }}
        h1, h2, h3, h4 {{
            font-family: 'Times New Roman', Times, Georgia, serif;
            color: #0b1a28;
            font-weight: bold;
        }}
        h1 {{
            font-size: 18pt;
            text-align: center;
            margin-top: 35px;
            margin-bottom: 20px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        h2 {{
            font-size: 15pt;
            margin-top: 28px;
            margin-bottom: 14px;
            border-bottom: 1.5px solid #256D68;
            padding-bottom: 4px;
        }}
        h3 {{
            font-size: 13pt;
            margin-top: 20px;
            margin-bottom: 10px;
        }}
        p {{
            text-align: justify;
            margin-bottom: 12px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            font-size: 10.5pt;
        }}
        th, td {{
            border: 1px solid #777777;
            padding: 7px 10px;
            text-align: left;
        }}
        th {{
            background-color: #f0f4f4;
            font-weight: bold;
            color: #111111;
        }}
        tr:nth-child(even) {{
            background-color: #fafbfc;
        }}
        .mermaid-container {{
            text-align: center;
            margin: 25px 0;
            padding: 15px;
            background: #ffffff;
            border: 1px solid #e1e4e8;
            border-radius: 4px;
            overflow-x: auto;
        }}
        pre.mermaid {{
            margin: 0;
            font-family: inherit;
        }}
        code {{
            font-family: Consolas, 'Courier New', monospace;
            background: #f1f3f5;
            padding: 2px 5px;
            font-size: 10pt;
            border-radius: 3px;
        }}
        pre code {{
            display: block;
            padding: 12px;
            overflow-x: auto;
            background: #f8f9fa;
            border: 1px solid #dcdfe3;
        }}
        blockquote {{
            border-left: 4px solid #256D68;
            padding: 8px 16px;
            margin: 15px 0;
            background: #f4f8f8;
            font-style: italic;
        }}
        @media print {{
            body {{
                background-color: #ffffff;
            }}
            .print-toolbar {{
                display: none !important;
            }}
            .report-page {{
                max-width: 100%;
                margin: 0;
                padding: 0;
                border: none;
                box-shadow: none;
            }}
            h1 {{
                page-break-before: always;
            }}
            h1:first-of-type {{
                page-break-before: avoid;
            }}
            h2, h3 {{
                page-break-after: avoid;
            }}
            table, .mermaid-container {{
                page-break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>
    <div class="print-toolbar no-print">
        <div>
            <strong>JalDrishti-AI Major Project Report</strong> — BML Munjal University CSE Format
        </div>
        <div>
            <button class="print-btn" onclick="window.print()">Print / Save as PDF</button>
        </div>
    </div>
    <div class="report-page">
        {html_body}
    </div>
</body>
</html>"""

    html_path.write_text(template, encoding="utf-8")
    print(f"HTML report successfully generated at: {html_path}")
    print(f"File size: {html_path.stat().st_size:,} bytes")

if __name__ == "__main__":
    main()
