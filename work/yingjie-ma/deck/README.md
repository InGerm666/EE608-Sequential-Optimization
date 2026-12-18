# Final deck source

The 20-slide EE 608 deck is in [`final/slides/EE608_final_presentation.pptx`](../../../final/slides/EE608_final_presentation.pptx), with a PDF export beside it. It uses the dark look of our ME650 presentation.

**Edit in PowerPoint.** Open the `.pptx`, change your slides and export the PDF. Every text box and table can be edited.

**Or rebuild from code.** Run these from the repository root, with python-pptx installed (`pip install -r requirements.txt`):

```sh
python work/yingjie-ma/deck/figs_dark.py   # dark versions of the report figures -> figs_dark/
python final/slides/build.py               # -> final/slides/EE608_final_presentation.pptx
python final/slides/build.py --pdf         # also the PDF and page 9 preview (macOS + PowerPoint)
```

A rebuild overwrites hand edits to the `.pptx`. Use one route per change.

| File | Slides |
|---|---|
| `slides_01_04.py` | Title, contributions and AI contribution, problem, model |
| `slides_05_09.py` | Proposed solution and the worked example |
| `slides_10_14.py` | Validation |
| `slides_15_20.py` | Key insights, conclusions, future work |
| `style.py` | Shared colours, fonts, header, columns, tables |

`figs_dark.py` reads `../report/figs.py` and swaps its palette, so both decks show the same data. Numbers come from `../report/facts.json`.
