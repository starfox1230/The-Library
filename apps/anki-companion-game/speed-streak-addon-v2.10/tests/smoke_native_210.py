"""Exercise real Anki/Qt widgets against an isolated profile, without opening Anki."""
import importlib
import json
import os
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
from zipfile import ZipFile

os.environ['QT_QPA_PLATFORM'] = 'windows' if sys.platform == 'win32' and '--screenshots' in sys.argv else 'offscreen'
import aqt
import anki.lang
from aqt.qt import QApplication, QMainWindow, QWidget, QHBoxLayout

ROOT = Path(__file__).resolve().parents[1]
app = QApplication.instance() or QApplication([])
anki.lang.set_lang('en_US')
mw = aqt.mw = QMainWindow()
mw.col = mw.reviewer = None
mw.state = 'deckBrowser'
mw.resize(1400, 900)

def check(temp):
    folder = temp / 'speed_streak_v2_10'
    with ZipFile(ROOT / 'speed_streak_v2_10.ankiaddon') as archive:
        archive.extractall(folder)
    (folder / 'user_files').mkdir()
    (folder / 'user_files' / 'enable-suggestion-lab').touch()
    mw.pm = SimpleNamespace(profileFolder=lambda: str(temp/'test-profile'))
    config=json.loads((folder/'config.json').read_text())
    mw.addonManager = SimpleNamespace(addonFromModule=lambda _:folder.name, getConfig=lambda _:config,writeConfig=lambda _,value:config.update(value))
    module = ModuleType(folder.name)
    module.__path__ = [str(folder)]
    sys.modules[folder.name]=module
    overlay = importlib.import_module(folder.name+'.reviewer_overlay')
    settings = importlib.import_module(folder.name+'.settings_dialog')
    lab = importlib.import_module(folder.name+'.suggestion_dialog')
    pane = importlib.import_module(folder.name+'.pane_controls')
    controller = overlay.ReviewerOverlayController()
    controller._main_window_geometry_tracker._emit_geometry_changed()
    assert controller.lab.authorized
    controller.engine.state.appearance_mode="light"
    controller._sync_light_theme()
    dialog = settings.SettingsDialog(controller)
    if "--screenshots" in sys.argv:
        target = ROOT / "tests" / "light-210"
        target.mkdir(exist_ok=True)
        from aqt.qt import Qt, QToolButton
        hidden = Qt.WidgetAttribute.WA_DontShowOnScreen
        dialog.setAttribute(hidden)
        dialog.resize(1120,830)
        dialog.show()
        for name, page, key in (
                ("scoring","gameplay",None), ("review-controls","gameplay","touch"),
                ("timer-options","visuals","quiet"), ("pane-colors","visuals","single_color"),
                ("run-options","timers","exit_reset")):
            dialog._select_settings_page(page)
            app.processEvents()
            titles = {"touch":"Review controls","quiet":"Timer Appearance",
                      "single_color":"Pane and colors","exit_reset":"General Timers"}
            for toggle in dialog.settings_scroll.findChildren(QToolButton):
                if toggle.text() in titles.values():
                    toggle.setChecked(toggle.text()==titles.get(key))
            app.processEvents()
            if key:
                assert dialog._review_options[key].isVisible(),key
                if key=="single_color":
                    dialog._review_options[key].click()
                dialog.settings_scroll.ensureWidgetVisible(dialog._review_options[key],32,230)
            app.processEvents()
            assert dialog.grab().save(str(target / (name+".png")))
        dialog._review_options["single_color"].click()
        preview = lab.SuggestionDialog(dialog,controller,"saved")
        preview.setAttribute(hidden)
        preview.show()
        app.processEvents()
        assert preview.grab().save(str(target/"lab.png"))
        preview.hide()
        dialog.hide()
    for option in ('single_color','width','touch','exit_reset','deck_finish','quiet'):
        box = dialog._review_options[option]
        assert not box.isChecked()
        box.click()
        assert controller.lab.active(option)
        box.click()
    dialog.balance_style.setCurrentIndex(1)
    assert controller.engine.trial_saved
    dialog.balance_style.setCurrentIndex(2)
    assert controller.engine.trial_bank and not controller.engine.trial_saved
    dialog.balance_style.setCurrentIndex(0)
    assert not controller.engine.trial_bank
    trials = lab.SuggestionDialog(dialog,controller)
    for i in range(trials.list.count()):
        trials.list.setCurrentRow(i)
        if trials.idea.live and trials.idea.key not in ('move_flag','shuffle'):
            trials.try_box.click()
            assert controller.lab.active(trials.idea.key)
            trials.try_box.click()
    controller.lab.configure("width", True)
    class Web(QWidget):
        factor=1.0
        def zoomFactor(self):
            return self.factor
        def setZoomFactor(self,value):
            self.factor=value
    host=controller._sidebar_container=QWidget()
    if "--screenshots" in sys.argv:
        host.setAttribute(hidden)
    host.resize(920,780)
    layout=QHBoxLayout(host)
    web=controller._sidebar_web=Web(host)
    grip=controller._pane_divider=pane.PaneDivider(host,controller)
    layout.addWidget(web)
    layout.addWidget(grip)
    layout.addStretch()
    host.show()
    controller.display_mode="inline"
    grip.change(210,1)
    assert web.width()==210 and web.zoomFactor()<.7
    grip.reset()
    assert web.width()==316 and web.zoomFactor()==1
    controller.lab.configure("width", False)
    controller._apply_sidebar_width()
    web.setZoomFactor(.83)
    controller._apply_sidebar_width()
    assert web.zoomFactor()==.83
    host.close()
    controller._sidebar_web=controller._sidebar_container=None
    from anki.collection import OpChanges
    moves = controller.moves
    controller.lab.configure("move_flag", True)
    controller.lab.data["deck_id"] = 20
    status = SimpleNamespace(last_step=1, undo="Flag", redo="")
    card = SimpleNamespace(did=10, odid=0, flags=4)
    def assign(ids, dest):
        assert ids == [1]
        card.did = dest
        status.last_step += 1
        return SimpleNamespace(count=1, changes=OpChanges(card=True))
    col = SimpleNamespace(
        get_card=lambda cid:card,
        db=SimpleNamespace(all=lambda query:[(1,card.did,card.odid,card.flags)]),
        decks=SimpleNamespace(get=lambda did,default:{"name":str(did),"dyn":did==40}),
        undo_status=lambda:status, set_deck=assign,
        merge_undo_entries=lambda step:setattr(status,"last_step",step))
    outbound = [(1,10,20,4,False)]
    for guard in ("wrong-step", "redo", "filtered", "changed-flag", "moved"):
        status.redo = "Undo" if guard=="redo" else ""
        card.odid = 3 if guard=="filtered" else 0
        card.flags = 2 if guard=="changed-flag" else 4
        card.did = 30 if guard=="moved" else 10
        assert not moves.perform(col,outbound,2 if guard=="wrong-step" else 1)[1]
    card.did=10
    assert moves.perform(col,outbound,1)[0].card and card.did==20 and status.last_step==1
    card.flags=0
    back=moves.transitions(col,4)
    controller.lab.data["return_on_clear"]=False
    assert not moves.perform(col,back,1)[1] and card.did==20
    controller.lab.data["return_on_clear"]=True
    assert moves.perform(col,back,1)[1] and card.did==10
    card.flags=4
    moves.perform(col,outbound,1)
    card.did=30
    assert not moves.transitions(col,4)
    assert not moves.origins
    card.did=20
    card.flags=0
    assert not moves.transitions(col,4)
    print("Review Later safeguards and return passed",flush=True)
    print('Settings, trials, timer switching, resize and reset passed',flush=True)

with tempfile.TemporaryDirectory() as temp:
    check(Path(temp))
