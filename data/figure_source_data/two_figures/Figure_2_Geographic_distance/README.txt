Figure: ci_vs_geographic_distance_nature

raw_data/: Available upstream input files to the plotting workflow. Some are derived CI or similarity tables; original survey responses and raw satellite observations are not included.
plotting_data/: Panel-level observations, statistical summaries, and the Excel workbook.
figures/: Original PNG/PDF from the repository.
code/: Original plotting code plus replot.py entry point. Run `python code/replot.py` after installing code/requirements.txt and Liberation Sans. Output is written under figures/reproduced/.

One panel: seven great-circle distance groups using all 8,385 unordered K=1000 city pairs. Distances use the original haversine formula and 6371.0088 km Earth radius.
Panel row counts: {"a": 8385}
The data and descriptions are in English.
