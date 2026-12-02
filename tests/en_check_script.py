import sys, re
sys.path.insert(0, '.')
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QAbstractButton, QComboBox, QGroupBox, QTableWidget, QListWidget
from rubik_cfop import i18n
from rubik_cfop.ui import settings, sound
app = QApplication(sys.argv)
settings.use_memory_store(); sound.enabled = False
i18n.set_language('en'); i18n.install()
from rubik_cfop.ui.main_window import MainWindow
from rubik_cfop.ui.theme import STYLESHEET
from rubik_cfop.core.cube import Cube
app.setStyle("Fusion"); app.setStyleSheet(STYLESHEET)
w = MainWindow(sys.argv[1]); i18n.translate_tree(w); w.resize(1280, 800); w.show(); app.processEvents()
viet = re.compile(r"[à-ỹÀ-ỸđĐ]")
left = set()
def scan():
    for x in w.findChildren(QWidget):
        texts = []
        if isinstance(x, (QLabel, QAbstractButton)): texts.append(x.text())
        if isinstance(x, QGroupBox): texts.append(x.title())
        if isinstance(x, QComboBox) and not x.property("no_tr"): texts += [x.itemText(i) for i in range(x.count())]
        if isinstance(x, QListWidget): texts += [x.item(i).text() for i in range(x.count())]
        if isinstance(x, QTableWidget):
            texts += [x.item(r, c).text() for r in range(x.rowCount()) for c in range(x.columnCount()) if x.item(r, c)]
        for t in texts:
            for line in re.split(r"<br>|\n", t):
                if viet.search(line): left.add(line[:140])
# exercise
w.tutor.cube.ms_per_turn = 0
for m in range(4):
    w.tutor.method.setCurrentIndex(m)
    for k in range(len(w.tutor.solution.steps)):
        w.tutor.goto(w.tutor._step_start(k)); scan()
w.play.new_scramble(); w.play.hint(); scan()
w.input.scr_edit.setText("R U"); w.input._from_scramble(); c=list(w.input.net.text()); c[8],c[9]=c[9],c[8]; w.input.net.set_colors(''.join(c)); w.input.check(); scan()
w.input._clear(); w.input._autofill(); scan()
w.trainer._choose(0); scan()
for i in range(4): w.tabs.setCurrentIndex(i); scan()
from rubik_cfop.analysis.reconstruct import analyze
from rubik_cfop.solver.cfop.solver import CFOPSolver
from rubik_cfop.ui.analysis_view import AnalysisDialog
sol = CFOPSolver('2-look').solve(Cube.from_scramble("R U F' D2 L B' R2")).all_moves()
d = AnalysisDialog(analyze("R U F' D2 L B' R2", sol, list(range(100, 100*(len(sol)+1), 100))), parent=w)
for x in d.findChildren(QLabel):
    for line in re.split(r"<br>|\n", x.text()):
        if viet.search(line): left.add(line[:140])
w.tabs.setCurrentWidget(w.tutor); w.tutor.method.setCurrentIndex(0); w.tutor.goto(3); app.processEvents(); 
w.tabs.setCurrentWidget(w.trainer); app.processEvents(); 
print(len(left)); print("\n".join(sorted(left)))
