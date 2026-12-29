# -*- coding: utf-8 -*-
"""The BTB look, shared by every tool."""
import os

from pyrevit import forms

FOLDER = os.path.dirname(__file__)


class BTBWindow(forms.WPFWindow):
    """A window that already knows the BTB colours, logo and buttons."""

    def __init__(self, xaml_file):
        # The styles go in first, because the window's layout uses them.
        self.merge_resource_dict(os.path.join(FOLDER, "styles.xaml"))
        forms.WPFWindow.__init__(self, xaml_file)
        self.set_icon(os.path.join(FOLDER, "window-icon.png"))

    def close_click(self, sender, args):
        self.Close()


class MessageWindow(BTBWindow):
    def __init__(self, heading, message):
        BTBWindow.__init__(self, os.path.join(FOLDER, "MessageWindow.xaml"))
        self.heading.Text = heading
        self.message.Text = message


def show_message(heading, message):
    MessageWindow(heading, message).show_dialog()
