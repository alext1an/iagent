# openpyxl.cell.cell.Cell

_Generated from openpyxl 3.1.5._

Describes cell associated properties.

Properties of interest include style, type, value, and address.

## check_error

`check_error(self, value)`

Tries to convert Error" else N/A

## check_string

`check_string(self, value)`

Check string coding, length, and line break character

## col_idx

`col_idx`

The numerical index of the column

## comment

`comment`

Returns the comment associated with this cell

:type: :class:`openpyxl.comments.Comment`

## coordinate

`coordinate`

This cell's coordinate (ex. 'A5')

## hyperlink

`hyperlink`

Return the hyperlink target or an empty string

## internal_value

`internal_value`

Always returns the value for excel.

## is_date

`is_date`

True if the value is formatted as a date

:type: bool

## offset

`offset(self, row=0, column=0)`

Returns a cell location relative to this cell.

:param row: number of rows to offset
:type row: int

:param column: number of columns to offset
:type column: int

:rtype: :class:`openpyxl.cell.Cell`

## value

`value`

Get or set the value held in the cell.

:type: depends on the value (string, float, int or
    :class:`datetime.datetime`)
