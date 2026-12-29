# -*- coding: utf-8 -*-
import os

from pyrevit import DB, revit
from btbtools.windows import BTBWindow, show_message

TOOL_NAME = "Auto Number Views"


# ---------------------------------------------------------------- the views

class PlacedView(object):
    """One view on the sheet: its name, its number and where it sits."""

    def __init__(self, viewport, name):
        self.name = name
        self.number = viewport.get_Parameter(
            DB.BuiltInParameter.VIEWPORT_DETAIL_NUMBER
        )
        box = viewport.GetBoxOutline()
        # Each side is stored as (start, end). Revit measures upwards, so the
        # minus sign turns it around: the top of the sheet comes first.
        self.across = (box.MinimumPoint.X, box.MaximumPoint.X)
        self.down = (-box.MaximumPoint.Y, -box.MinimumPoint.Y)


def get_views(doc, sheet):
    """Collect the views on the sheet, without the legends."""
    views = []
    for viewport_id in sheet.GetAllViewports():
        viewport = doc.GetElement(viewport_id)
        view = doc.GetElement(viewport.ViewId)
        if view.ViewType != DB.ViewType.Legend:
            views.append(PlacedView(viewport, view.Name))
    return views


# ---------------------------------------------------------------- the order

def middle(side):
    return (side[0] + side[1]) / 2.0


def in_same_line(side_a, side_b):
    """True if the middle of one falls between the start and end of the other."""
    return (
        side_a[0] <= middle(side_b) <= side_a[1]
        or side_b[0] <= middle(side_a) <= side_b[1]
    )


def split_into_lines(views, get_side):
    """Split the views into rows (or columns), first one first."""
    waiting = sorted(views, key=lambda view: middle(get_side(view)))
    lines = []
    while waiting:
        first = waiting[0]
        line = []
        others = []
        for view in waiting:
            if in_same_line(get_side(first), get_side(view)):
                line.append(view)
            else:
                others.append(view)
        lines.append(line)
        waiting = others
    return lines


def put_in_order(views, by_row):
    """Return the views in the order they should be numbered."""
    def across(view):
        return view.across

    def down(view):
        return view.down

    if by_row:
        main, other = down, across
    else:
        main, other = across, down

    ordered = []
    for line in split_into_lines(views, main):
        for stack in split_into_lines(line, other):
            ordered.extend(sorted(stack, key=lambda view: middle(main(view))))
    return ordered


# ---------------------------------------------------------------- the numbers

def is_already_numbered(ordered):
    wanted = [str(count) for count in range(1, len(ordered) + 1)]
    return [view.number.AsString() for view in ordered] == wanted


def get_free_prefix(views):
    """A start for the temporary numbers that no view on the sheet uses yet."""
    used = [(view.number.AsString() or "").lower() for view in views]
    prefix = "btb-temp-"
    while any(number.startswith(prefix) for number in used):
        prefix += "x-"
    return prefix


def set_number(view, number):
    if not view.number.Set(number):
        raise ValueError("Revit refused number %s for %s." % (number, view.name))


def renumber(doc, ordered):
    """Number the views 1, 2, 3... as one Undo step."""
    temporary = get_free_prefix(ordered)
    transaction = DB.Transaction(doc, TOOL_NAME)
    transaction.Start()
    try:
        # First a temporary number for every view, so that 1, 2, 3... are free.
        for count, view in enumerate(ordered, 1):
            set_number(view, temporary + str(count))
        # Then the final numbers.
        for count, view in enumerate(ordered, 1):
            set_number(view, str(count))
        if transaction.Commit() != DB.TransactionStatus.Committed:
            raise ValueError("Revit did not accept the new numbers.")
    finally:
        # Still open here means something went wrong: put everything back.
        if transaction.HasStarted() and not transaction.HasEnded():
            transaction.RollBack()


# ---------------------------------------------------------------- the window

class OrderWindow(BTBWindow):
    """Asks: by row or by column? The layout is in OrderWindow.xaml."""

    def __init__(self, sheet, view_count):
        folder = os.path.dirname(__file__)
        BTBWindow.__init__(self, os.path.join(folder, "OrderWindow.xaml"))
        self.sheet_info.Text = "Sheet %s, views to number: %s" % (
            sheet.SheetNumber, view_count
        )
        self.confirmed = False

    def number_click(self, sender, args):
        self.confirmed = True
        self.Close()


def say(message):
    show_message(TOOL_NAME, message)


# ---------------------------------------------------------------- the button


def main():
    doc = revit.doc

    # 1. Check that a sheet is open.
    sheet = doc.ActiveView
    if not isinstance(sheet, DB.ViewSheet):
        say("Please open a sheet first, then click the button again.")
        return

    # 2. Collect the views, without legends and schedules.
    views = get_views(doc, sheet)
    if not views:
        say("There are no views to number on this sheet.")
        return

    # 3. Ask: by row or by column?
    window = OrderWindow(sheet, len(views))
    window.show_dialog()
    if not window.confirmed:
        return

    # 4. Work out the order.
    ordered = put_in_order(views, by_row=window.by_row.IsChecked)

    # 5. Stop if the numbers are already right.
    if is_already_numbered(ordered):
        say("The views are already in order. Nothing was changed.")
        return

    # 6 and 7. Change the numbers, or put everything back if Revit refuses.
    try:
        renumber(doc, ordered)
    except Exception as error:
        say("The numbers were not changed.\n\n%s" % error)
        return

    # 8. Say what was done.
    if len(ordered) == 1:
        say("1 view numbered.")
    else:
        say("%s views numbered." % len(ordered))


if __name__ == "__main__":
    main()
