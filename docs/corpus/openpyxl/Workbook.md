# openpyxl.Workbook

_Generated from openpyxl 3.1.5._

Workbook is the container for all other parts of the document.

## active

`active`

Get the currently active sheet or None

:type: :class:`openpyxl.worksheet.worksheet.Worksheet`

## add_named_style

`add_named_style(self, style)`

Add a named style

## chartsheets

`chartsheets`

A list of Chartsheets in this workbook

:type: list of :class:`openpyxl.chartsheet.chartsheet.Chartsheet`

## close

`close(self)`

Close workbook file if open. Only affects read-only and write-only modes.

## copy_worksheet

`copy_worksheet(self, from_worksheet)`

Copy an existing worksheet in the current workbook

.. warning::
    This function cannot copy worksheets between workbooks.
    worksheets can only be copied within the workbook that they belong

:param from_worksheet: the worksheet to be copied from
:return: copy of the initial worksheet

## create_named_range

`create_named_range(self, name, worksheet=None, value=None, scope=None)`

Create a new named_range on a worksheet

        

.. note::
    Deprecated: Assign scoped named ranges directly to worksheets or global ones to the workbook. Deprecated in 3.1

## create_sheet

`create_sheet(self, title=None, index=None)`

Create a worksheet (at an optional index).

:param title: optional title of the sheet
:type title: str
:param index: optional position at which the sheet will be inserted
:type index: int

## get_index

`get_index(self, worksheet)`

Return the index of the worksheet.

.. note::
    Deprecated: Use wb.index(worksheet)

## get_sheet_by_name

`get_sheet_by_name(self, name)`

Returns a worksheet by its name.

:param name: the name of the worksheet to look for
:type name: string



.. note::
    Deprecated: Use wb[sheetname]

## get_sheet_names

`get_sheet_names(self)`

.. note::
    Deprecated: Use wb.sheetnames

## index

`index(self, worksheet)`

Return the index of a worksheet.

## mime_type

`mime_type`

The mime type is determined by whether a workbook is a template or
not and whether it contains macros or not. Excel requires the file
extension to match but openpyxl does not enforce this.

## move_sheet

`move_sheet(self, sheet, offset=0)`

Move a sheet or sheetname

## named_styles

`named_styles`

List available named styles

## path

`path`

str(object='') -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object.__str__() (if defined)
or repr(object).
encoding defaults to 'utf-8'.
errors defaults to 'strict'.

## remove

`remove(self, worksheet)`

Remove `worksheet` from this workbook.

## remove_sheet

`remove_sheet(self, worksheet)`

Remove `worksheet` from this workbook.

.. note::
    Deprecated: Use wb.remove(worksheet) or del wb[sheetname]

## save

`save(self, filename)`

Save the current workbook under the given `filename`.
Use this function instead of using an `ExcelWriter`.

.. warning::
    When creating your workbook using `write_only` set to True,
    you will only be able to call this function once. Subsequent attempts to
    modify or save the file will raise an :class:`openpyxl.shared.exc.WorkbookAlreadySaved` exception.

## sheetnames

`sheetnames`

Returns the list of the names of worksheets in this workbook.

Names are returned in the worksheets order.

:type: list of strings

## style_names

`style_names`

List of named styles

## template

`template`

Returns True when the argument is true, False otherwise.
The builtins True and False are the only two instances of the class bool.
The class bool is a subclass of the class int, and cannot be subclassed.

## worksheets

`worksheets`

A list of sheets in this workbook

:type: list of :class:`openpyxl.worksheet.worksheet.Worksheet`
