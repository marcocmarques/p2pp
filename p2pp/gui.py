__author__ = 'Tom Van den Eede'
__copyright__ = 'Copyright 2018-2022, Palette2 Splicer Post Processing Project'
__credits__ = ['Tom Van den Eede',
               'Tim Brookman'
               ]
__license__ = 'GPLv3'
__maintainer__ = 'Tom Van den Eede'
__email__ = 'P2PP@pandora.be'

from PyQt5 import uic, QtWebEngineWidgets
from PyQt5.QtWidgets import QApplication, QTabWidget, QTextBrowser
from PyQt5.QtGui import QFont, QFontDatabase
import traceback
import image_rc
import p2pp.variables as v
import p2pp.colornames as colornames
import version
import sys
import os
import traceback
import html
import re

last_pct = -10

ui_file = "p2pp.ui"


def logexception(e):
    create_emptyline()
    log_warning("We're sorry but an unexpected error occurred while processing your file")
    log_warning("Please sumbit an issue report on https://github.com/tomvandeneede/p2pp")
    create_emptyline()
    create_logitem("<b>Error:</b> {}".format(e))
    tb = traceback.format_tb(e.__traceback__)
    create_emptyline()
    create_logitem("<b>Traceback Info:</b>")
    for line in tb:
        create_logitem("{}".format(line))


def group_warnings(warnings):
    """Collapse warnings that only differ in their numbers: [[count, first example], ...] in first-seen order."""
    groups = {}
    for warning in warnings:
        text = warning.lstrip(";").strip()
        key = re.sub(r"-?\d+(\.\d+)?", "#", text)
        if key in groups:
            groups[key][0] += 1
        else:
            groups[key] = [1, text]
    return list(groups.values())


def summary_html():
    if v.process_warnings:
        status = '<h2 style="color:#b35900">&#9888; Completed with {} warning{}</h2>'.format(
            len(v.process_warnings), "" if len(v.process_warnings) == 1 else "s")
    else:
        status = '<h2 style="color:#1a7f37">&#10004; Ready to print</h2>'

    stats = [("Splices", len(v.splice_extruder_position)),
             ("Pings", len(v.ping_extruder_position)),
             ("Filament", "{:.2f} m".format(v.total_material_extruded / 1000))]
    if v.printing_time:
        stats.append(("Print time", "{}h {:02}m".format(int(v.printing_time // 3600), int(v.printing_time % 3600 // 60))))
    cells = "".join('<td style="padding:6px 24px 6px 0"><span style="font-size:20pt"><b>{}</b></span><br>'
                    '<span style="color:#666">{}</span></td>'.format(value, label) for label, value in stats)

    rows = ""
    for i in range(len(v.palette_inputs_used)):
        if v.palette_inputs_used[i]:
            filament_id = v.filament_ids[i] if i < len(v.filament_ids) else ""
            rows += ('<tr><td bgcolor="#{0}" width="22">&nbsp;</td><td>&nbsp;Input {1}</td><td>{2}</td><td>{3}</td>'
                     '<td align="right">{4:.0f} mm</td><td style="color:#666">{5}</td></tr>').format(
                v.filament_color_code[i], i + 1, html.escape(v.filament_type[i]),
                colornames.find_nearest_colour(v.filament_color_code[i]), v.material_extruded_per_color[i],
                html.escape(filament_id))

    parts = [status, '<p style="color:#666">{}</p>'.format(html.escape(form.filename.text())),
             "<table><tr>{}</tr></table>".format(cells),
             '<h3>Inputs</h3><table cellspacing="0" cellpadding="4">{}</table>'.format(rows)]
    if v.process_warnings:
        warning_rows = "".join('<tr><td align="right" style="color:#b35900"><b>{}&times;</b></td><td>{}</td></tr>'.format(
            count, html.escape(example)) for count, example in group_warnings(v.process_warnings))
        parts.append('<h3>Warnings</h3><table cellpadding="3">{}</table>'
                     '<p style="color:#666">Full details are in the Log tab.</p>'.format(warning_rows))
    return "".join(parts)


def print_summary(summary):
    create_logitem("")
    create_logitem("-" * 40, "blue")
    create_logitem("Print Summary", "blue")
    create_logitem("-" * 40, "blue")
    create_emptyline()
    create_logitem("Number of splices:    {0:5}".format(len(v.splice_extruder_position)))
    create_logitem("Number of pings:      {0:5}".format(len(v.ping_extruder_position)))
    create_logitem("Total print length {:-8.2f}mm".format(v.total_material_extruded))

    if v.full_purge_reduction or v.tower_delta:
        create_emptyline()
        create_logitem("Tower Delta Range  {:.2f}mm -  {:.2f}mm".format(v.min_tower_delta, v.max_tower_delta))
    create_emptyline()

    create_logitem("Inputs/Materials used:")
    create_logitem("-" * 22)

    for i in range(len(v.palette_inputs_used)):
        if v.palette_inputs_used[i]:
            create_colordefinition(0, i + 1, v.filament_type[i], v.filament_color_code[i],
                                   v.material_extruded_per_color[i])

    create_emptyline()
    for line in summary:
        create_logitem(line[1:].strip(), "black", False)
    create_emptyline()

    form.summary.setHtml(summary_html())
    tabs.setCurrentWidget(form.summary)


def progress_string(pct):
    global last_pct
    if pct - last_pct < 2:
        return
    if int(last_pct/10) != int(pct/10):
        app.sync()

    form.progress.setProperty("value", min(100, pct))
    if pct >= 100:
        form.label_5.setText("")
        if len(v.process_warnings) == 0:
            form.label_6.setText("COMPLETED OK")
            form.label_6.setStyleSheet("color: #1a7f37")
        else:
            form.label_6.setText("COMPLETED WITH WARNINGS")
            form.label_6.setStyleSheet("color: #b35900")

    last_pct = pct


def create_logitem(text, color="#000000", force_update=True, position=0):
    word = '<span style=\" color: {}\">  {}</span>'.format(color, text)
    form.textBrowser.append(word)


def create_colordefinition(reporttype, p2_input, filament_type, color_code, filamentused):

    name = "----"
    if reporttype == 0:
        name = "Input"
    if reporttype == 1:
        name = "Filament"

    try:
        filament_id = v.filament_ids[p2_input - 1]
    except IndexError:
        filament_id = ""

    word = ''
    if reporttype == 0:
        word = "  \t{}  {} {:-8.2f}mm - {} <span style=\" color: #{};\">[######]</span>   \t{:15} {} ".format(name, p2_input, filamentused, filament_type, color_code, colornames.find_nearest_colour(color_code), filament_id)

    if reporttype == 1:
        word = "  \t{}  {}  - {} <span style=\" color: #{};\">[######]]</span>   \t{:15} {}".format(name, p2_input, filament_type, color_code, colornames.find_nearest_colour(color_code), filament_id)

    form.textBrowser.append(word)


def create_emptyline():
    create_logitem('')


def on_click():
    sys.exit(0)


def close_button_enable():
    if not v.exit_enabled:
        form.exitButton.clicked.connect(on_click)
        form.exitButton.setEnabled(True)
        v.exit_enabled = True
        app.exec_()


def setfilename(text):
    form.filename.setText(text)
    if text == "":
        form.filename.setText('')
        form.label_4.setText('')


def log_warning(text):
    v.process_warnings.append(";" + text)
    create_logitem(text, "#FF0000")


# SECTION MAIN Routine

if sys.platform == 'darwin' or sys.platform == 'linux':
    if len(os.path.dirname(sys.argv[0])) > 0:
        ui = "{}/{}".format(os.path.dirname(sys.argv[0]), ui_file)
    else:
        ui = ui_file
else:
    ui = "p2pp.ui"
    if len(os.path.dirname(sys.argv[0])) > 0:
        ui = "{}\\{}".format(os.path.dirname(sys.argv[0]), ui_file)
    else:
        ui = ui_file

app = QApplication([])
Form, Window = uic.loadUiType(ui)
window = Window()
form = Form()
form.setupUi(window)
tabs = QTabWidget()
form.summary = QTextBrowser()
form.summary.setHtml('<p style="color:#666">Processing&hellip;</p>')
form.v.replaceWidget(form.textBrowser, tabs)
tabs.addTab(form.summary, "Summary")
tabs.addTab(form.textBrowser, "Log")
tabs.setCurrentWidget(form.textBrowser)
create_logitem("P2PP Version: {}".format(version.Version))
create_logitem("Python Version: {}".format(sys.version.split(' ')[0]))
create_logitem("Platform: {}".format(sys.platform))
create_emptyline()

# system font for the header instead of Courier; the log keeps a fixed-width font for its tab-aligned columns
for widget in (form.label_4, form.filename, form.label_5, form.label_6, form.exitButton):
    font = QFont()
    font.setPointSize(widget.font().pointSize())
    font.setBold(widget.font().bold())
    widget.setFont(font)
form.textBrowser.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
window.show()
app.sync()


