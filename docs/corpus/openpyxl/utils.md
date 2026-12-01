# openpyxl.utils

_Generated from openpyxl 3.1.5._



## absolute_coordinate

`absolute_coordinate(coord_string)`

Convert a coordinate to an absolute coordinate string (B12 -> $B$12)

## cols_from_range

`cols_from_range(range_string)`

Get individual addresses for every cell in a range.
Yields one row at a time.

## coordinate_to_tuple

`coordinate_to_tuple(coordinate)`

Convert an Excel style coordinate to (row, column) tuple

## get_column_interval

`get_column_interval(start, end)`

Given the start and end columns, return all the columns in the series.

The start and end columns can be either column letters or 1-based
indexes.

## quote_sheetname

`quote_sheetname(sheetname)`

Add quotes around sheetnames if they contain spaces.

## range_boundaries

`range_boundaries(range_string)`

Convert a range string into a tuple of boundaries:
(min_col, min_row, max_col, max_row)
Cell coordinates will be converted into a range with the cell at both end

## range_to_tuple

`range_to_tuple(range_string)`

Convert a worksheet range to the sheetname and maximum and minimum
coordinate indices

## rows_from_range

`rows_from_range(range_string)`

Get individual addresses for every cell in a range.
Yields one row at a time.
