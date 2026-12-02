# Additional Worksheet Properties

These are advanced properties for particular behaviours, the most used ones are the "fitTopage" page setup property and the tabColor that define the background color of the worksheet tab.

## Available properties for worksheets

- "enableFormatConditionsCalculation"
- "filterMode"
- "published"
- "syncHorizontal"
- "syncRef"
- "syncVertical"
- "transitionEvaluation"
- "transitionEntry"
- "tabColor"

## Available fields for page setup properties

"autoPageBreaks" "fitToPage"

## Available fields for outlines

- "applyStyles"
- "summaryBelow"
- "summaryRight"
- "showOutlineSymbols"

Search <span class="title-ref">ECMA-376 pageSetup</span> for more details.

> [!NOTE]
> By default, outline properties are intitialized so you can directly modify each of their 4 attributes, while page setup properties don't. If you want modify the latter, you should first initialize a `openpyxl.worksheet.properties.PageSetupProperties` object with the required parameters. Once done, they can be directly modified by the routine later if needed.

    >>> from openpyxl.workbook import Workbook
    >>> from openpyxl.worksheet.properties import WorksheetProperties, PageSetupProperties
    >>>
    >>> wb = Workbook()
    >>> ws = wb.active
    >>>
    >>> wsprops = ws.sheet_properties
    >>> wsprops.tabColor = "1072BA"
    >>> wsprops.filterMode = False
    >>> wsprops.pageSetUpPr = PageSetupProperties(fitToPage=True, autoPageBreaks=False)
    >>> wsprops.outlinePr.summaryBelow = False
    >>> wsprops.outlinePr.applyStyles = True
    >>> wsprops.pageSetUpPr.autoPageBreaks = True

## Worksheet Views

There are also several convenient properties defined as worksheet views.

You can use `ws.sheet_view<openpyxl.worksheet.views.SheetView>` to set sheet attributes such as zoom, show formulas or if the tab is selected. <span class="title-ref">ws.sheet_view</span> returns the first view.

    >>> from openpyxl.workbook import Workbook
    >>>
    >>> wb = Workbook()
    >>> ws = wb.active
    >>>
    >>> ws.sheet_view.zoomScale = 85 # Sets 85% zoom
    >>> ws.sheet_view.showFormulas = True
    >>> ws.sheet_view.tabSelected = True

Worksheets can have multiple views which are rendered in Excel as "views.xlsx:1", "views.xlsx:2". These correspond to <span class="title-ref">ws.views.sheetView\[0\]</span> and <span class="title-ref">ws.views.sheetView\[1\]</span>, because they are zero-indexed.

Custom Sheetviews can also be defined.

## Fold (outline)

    >>> import openpyxl
    >>> wb = openpyxl.Workbook()
    >>> ws = wb.create_sheet()
    >>> ws.column_dimensions.group('A','D', hidden=True)
    >>> ws.row_dimensions.group(1,10, hidden=True)
    >>> wb.save('group.xlsx')
