# -*- coding: utf-8 -*-

import os
import sys
import traceback


def _first_valid_path(paths, validator):
    for path in paths:
        if path and validator(path):
            return os.path.normpath(path)

    return os.path.normpath(paths[0]) if paths else ""


def _is_prism_root(path):
    return os.path.exists(os.path.join(path, "Scripts", "PrismCore.py"))


def _is_guerilla_plugin_root(path):
    return os.path.exists(os.path.join(path, "Scripts", "Prism_Guerilla_init.py"))


def _default_prism_root():
    return _first_valid_path(
        [
            r"C:\Program Files\Prism2",
            r"C:\Program Files\Prism",
        ],
        _is_prism_root,
    )


def _default_guerilla_plugin_root():
    userProfile = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    besideThisFile = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    return _first_valid_path(
        [
            os.path.join(userProfile, "Documents", "Prism2", "plugins", "Guerilla"),
            besideThisFile,
        ],
        _is_guerilla_plugin_root,
    )


PRISM_ROOT = os.environ.get("PRISM_ROOT") or _default_prism_root()
PRISM_GUERILLA_PLUGIN = (
    os.environ.get("PRISM_GUERILLA_PLUGIN") or _default_guerilla_plugin_root()
)

pcore = None
_qapp = None
_COMMANDS = []
_WARMUP_SCHEDULED = False


class _SilentCoreUi(object):
    def __init__(self, core):
        self.core = core
        self.oldMethods = {}
        self.oldEnv = {}

    def __enter__(self):
        def silent_popup(*args, **kwargs):
            try:
                msg = args[0] if args else kwargs.get("msg", "")
                if msg:
                    print("Prism silent message: %s" % msg)
            except Exception:
                pass
            return None

        def silent_question(*args, **kwargs):
            return kwargs.get("escapeButton") or kwargs.get("default") or "Cancel"

        def silent_window(*args, **kwargs):
            return False

        for name, func in (
            ("popup", silent_popup),
            ("popupQuestion", silent_question),
            ("projectBrowser", silent_window),
            ("stateManager", silent_window),
            ("prismSettings", silent_window),
        ):
            if hasattr(self.core, name):
                self.oldMethods[name] = getattr(self.core, name)
                setattr(self.core, name, func)

        for name, value in (
            ("PRISM_SKIP_PROJECT_PATH_WARNING", "1"),
            ("PRISM_SILENT", "1"),
        ):
            self.oldEnv[name] = os.environ.get(name)
            os.environ[name] = value

        return self

    def __exit__(self, excType, excValue, excTraceback):
        for name, func in self.oldMethods.items():
            setattr(self.core, name, func)

        for name, value in self.oldEnv.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value

        return False


def _append_path(path):
    path = os.path.normpath(path)
    if path and os.path.exists(path) and path not in sys.path:
        sys.path.append(path)


def _prepend_env_path(name, path):
    path = os.path.normpath(path)
    if not path or not os.path.exists(path):
        return

    current = os.environ.get(name, "")
    paths = [p for p in current.split(os.pathsep) if p]
    normPaths = [os.path.normcase(os.path.normpath(p)) for p in paths]
    if os.path.normcase(path) not in normPaths:
        os.environ[name] = os.pathsep.join([path] + paths)


def _prepare_paths():
    os.environ.setdefault("PRISM_ROOT", PRISM_ROOT)
    os.environ.setdefault("PRISM_GUERILLA_PLUGIN", PRISM_GUERILLA_PLUGIN)
    _append_path(os.path.join(PRISM_ROOT, "Scripts"))
    _append_path(os.path.join(PRISM_GUERILLA_PLUGIN, "Scripts"))
    _prepend_env_path("PRISM_PLUGIN_PATHS", PRISM_GUERILLA_PLUGIN)


def _ensure_qapplication():
    global _qapp

    try:
        from qtpy.QtWidgets import QApplication
    except Exception:
        return None

    app = QApplication.instance()
    if app:
        return app

    _qapp = QApplication(sys.argv)
    return _qapp


def prismInit(openProjectBrowser=False):
    global pcore

    if pcore:
        return pcore

    _prepare_paths()
    _ensure_qapplication()
    import PrismCore

    prismArgs = []
    if not openProjectBrowser:
        prismArgs.append("noProjectBrowser")

    pcore = PrismCore.PrismCore(app="Guerilla", prismArgs=prismArgs)
    return pcore


def _warmPrism():
    try:
        prismInit(openProjectBrowser=False)
    except Exception:
        traceback.print_exc()


def _schedule_warmup():
    global _WARMUP_SCHEDULED

    if _WARMUP_SCHEDULED or "--nogui" in sys.argv:
        return

    try:
        from qtpy.QtCore import QTimer
    except Exception:
        return

    if not _ensure_qapplication():
        return

    _WARMUP_SCHEDULED = True
    QTimer.singleShot(2000, _warmPrism)


def _qt_is_valid(widget):
    if not widget:
        return False

    try:
        import shiboken2

        return shiboken2.isValid(widget)
    except Exception:
        try:
            widget.isVisible()
            return True
        except Exception:
            return False


def _show_widget(widget):
    widget.show()
    if widget.isMinimized():
        widget.showNormal()
    widget.activateWindow()
    widget.raise_()
    return widget


def projectBrowser():
    core = prismInit(openProjectBrowser=False)
    pb = getattr(core, "pb", None)
    if _qt_is_valid(pb):
        try:
            pb.checkVisibleTabs()
        except Exception:
            pass
        return _show_widget(pb)

    return core.projectBrowser()


def stateManager():
    core = prismInit(openProjectBrowser=False)
    sm = getattr(core, "sm", None)
    if _qt_is_valid(sm):
        return _show_widget(sm)

    return core.stateManager()


def prismSettings():
    core = prismInit(openProjectBrowser=False)
    return core.prismSettings()


def saveVersion():
    core = prismInit(openProjectBrowser=False)
    appPlugin = getattr(core, "appPlugin", None)

    with _SilentCoreUi(core):
        try:
            if appPlugin and hasattr(appPlugin, "_sync_project_from_scene"):
                appPlugin._sync_project_from_scene()
            if appPlugin and hasattr(appPlugin, "_sync_frame_range_from_shot"):
                appPlugin._sync_frame_range_from_shot()
        except Exception:
            traceback.print_exc()

        result = core.saveScene(versionUp=True, prismReq=True)

    if not result:
        print("Prism Save Version failed.")
        return False

    print("Prism saved version: %s" % result)
    return result


def _make_command(commandName, callback):
    import guerilla

    class PrismCommand(guerilla.command):
        @staticmethod
        def action(luaObj, window, x, y, suffix):
            try:
                callback()
            except Exception:
                traceback.print_exc()

    try:
        if guerilla.command.getcommandbyshortname(commandName):
            return None
    except Exception:
        pass

    cmd = PrismCommand(commandName)
    cmd.install("Prism")
    return cmd


def installGuerillaCommands():
    if _COMMANDS:
        return _COMMANDS

    commands = [
        ("Prism Save Version", saveVersion),
        ("Prism Project Browser", projectBrowser),
        ("Prism State Manager", stateManager),
        ("Prism Settings", prismSettings),
    ]

    for name, callback in commands:
        cmd = _make_command(name, callback)
        if cmd:
            _COMMANDS.append(cmd)

    _schedule_warmup()
    return _COMMANDS

