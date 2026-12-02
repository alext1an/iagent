# Chartsheets

Chartsheets are special worksheets which only contain charts. All the data for the chart must be on a different worksheet.

<div class="literalinclude">

chartsheet.py

</div>

!["Sample chartsheet"](chartsheet.png)

By default in Microsoft Excel, charts are chartsheets are designed to fit the page format of the active printer. By default in openpyxl, charts are designed to fit window in which they're displayed. You can flip between these using the <span class="title-ref">zoomToFit</span> attribute of the active view, typically <span class="title-ref">cs.sheetViews.sheetView\[0\].zoomToFit</span>
