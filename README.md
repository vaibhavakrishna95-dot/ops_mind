e# OpsMind - Operational Intelligence Platform

Folder guide
- app/            Flask application: app.py, templates/index.html, requirements.txt
- scripts/        make_dataset.py (CSV), make_images.py (workflow + mind map PNGs), make_presentation.js (PPTX via pptxgenjs)
- tests/          smoke_test.py (end-to-end test of server, models and agent)
- presentation/   OpsMind_Presentation.pptx and PDF copy
- images/         workflow.png, mindmap.png
- data/           sample_telemetry.csv

Run the app:   cd app && pip install -r requirements.txt && python app.py   (http://localhost:5000)
Run the test:  python tests/smoke_test.py
Rebuild extras (run from inside scripts/): python make_images.py ; node make_presentation.js
  (make_presentation.js needs: npm i pptxgenjs sharp react react-dom react-icons, and its applyTheme
   import path at the top pointed at the pptx skill's apply_theme.js, or remove that line)
Run make_dataset.py from the project root.

Data: simulated telemetry (cpu, latency, errors, throughput) with 4 incident types.
Platform: Python 3, Flask, NumPy, scikit-learn, PyTorch, Chart.js, optional Claude API (ANTHROPIC_API_KEY).
