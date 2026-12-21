"""Run directly with Anki's Python. No Anki window, profile or collection needed."""
import importlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType, SimpleNamespace
from zipfile import ZipFile


def main():
    import aqt
    import anki.lang
    from aqt.qt import QApplication, QDialog, QTimer, QWebEngineView, Qt
    app = QApplication.instance() or QApplication(["anki"])
    from aqt.qt import QEvent
    anki.lang.set_lang("en_US")
    observed = []

    class HiddenDialog(QDialog):
        def __init__(self, parent):
            super().__init__(parent)
            self.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
            QTimer.singleShot(15000, self.reject)
            QTimer.singleShot(0, self.check)

        def check(self):
            view = self.findChild(QWebEngineView)
            view.page().runJavaScript("""
              (() => {
                if (!document.querySelector('.acg-history-layer')) return '';
                const read=()=>document.getElementById('summary').textContent;
                const values=[read()];
                for (const id of ['original','full','next']) {
                  document.getElementById(id).click();
                  if (id === 'original') {
                    const doc=document.getElementById('published').contentDocument;
                    values.push(doc.getElementById('acgStreak').textContent);
                  } else values.push(read());
                }
                return values.join('|');
              })()
            """, self.result)

        def result(self, value):
            if not value:
                QTimer.singleShot(100, self.check)
                return
            observed.extend(value.split("|"))
            self.accept()

    with TemporaryDirectory() as tmp:
        root = Path(tmp) / 'speed_streak_v2_10'
        with ZipFile(Path(__file__).resolve().parents[1] / 'speed_streak_v2_10.ankiaddon') as archive:
            archive.extractall(root)
        pkg = ModuleType(root.name)
        pkg.__path__ = [str(root)]
        sys.modules[root.name] = pkg
        aqt.mw = SimpleNamespace(addonManager=SimpleNamespace(addonFromModule=lambda _: root.name))
        lab = importlib.import_module(root.name+'.suggestion_dialog')
        lab.QDialog = HiddenDialog
        lab.show_history_check(None, SimpleNamespace(lab=SimpleNamespace(active=lambda key: True)))
        assert [s.split()[0] for s in observed] == ['1,500','1500','1,500','1,501'], observed
        print('Native comparison:',observed)
        app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        app.processEvents()


if __name__ == '__main__':
    main()
