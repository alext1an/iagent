# Charts

## Chart types

The following charts are available:

<div class="toctree">

area bar bubble line scatter pie doughnut radar stock surface

</div>

## Creating a chart

Charts are composed of at least one series of one or more data points. Series themselves are comprised of references to cell ranges.

    >>> from openpyxl import Workbook
    >>> wb = Workbook()
    >>> ws = wb.active
    >>> for i in range(10):
    ...     ws.append([i])
    >>>
    >>> from openpyxl.chart import BarChart, Reference, Series
    >>> values = Reference(ws, min_col=1, min_row=1, max_col=1, max_row=10)
    >>> chart = BarChart()
    >>> chart.add_data(values)
    >>> ws.add_chart(chart, "E15")
    >>> wb.save("SampleChart.xlsx")

By default the top-left corner of a chart is anchored to cell E15 and the size is 15 x 7.5 cm (approximately 5 columns by 14 rows). This can be changed by setting the <span class="title-ref">anchor</span>, <span class="title-ref">width</span> and <span class="title-ref">height</span> properties of the chart. The actual size will depend on operating system and device. Other anchors are possible; see `openpyxl.drawing.spreadsheet_drawing` for further information.

## Working with axes

<div class="toctree">

limits_and_scaling secondary

</div>

## Change the chart layout

<div class="toctree">

chart_layout

</div>

## Styling charts

<div class="toctree">

pattern

</div>

## Advanced charts

Charts can be combined to create new charts:

<div class="toctree">

gauge

</div>

## Using chartsheets

Charts can be added to special worksheets called chartsheets:

<div class="toctree">

chartsheet

</div>

## Positioning charts

Position charts using anchors:

<div class="toctree">

anchors

</div>

## Advanced chart formatting

Use graphical properties for advanced chart formatting:

<div class="toctree">

graphical

</div>
