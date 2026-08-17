# -*- coding: utf-8 -*-

import os
import sys
import glob
import tempfile
import traceback

from qtpy.QtCore import *
from qtpy.QtGui import *
from qtpy.QtWidgets import *

from PrismUtils.Decorators import err_catcher as err_catcher


class Prism_Guerilla_Functions(object):
    STATE_PLUG = "PrismStates"
    IMPORTS_PLUG = "PrismImports"

    def __init__(self, core, plugin):
        self.core = core
        self.plugin = plugin
        self.stylesheetToBeSet = None
        self.guerillaThemeInstalled = False

        try:
            self.core.registerCallback(
                "onPluginsLoaded", self.onPluginsLoaded, plugin=self.plugin
            )
        except Exception:
            pass

        self._apply_prism_style()

    def _guerilla(self):
        import guerilla

        return guerilla

    def _document(self):
        return self._guerilla().Document()

    def _same_path(self, pathA, pathB):
        if not pathA or not pathB:
            return False

        normA = os.path.normcase(os.path.normpath(pathA)).rstrip("\\/")
        normB = os.path.normcase(os.path.normpath(pathB)).rstrip("\\/")
        return normA == normB

    def _plug_value(self, plug, default=None):
        try:
            value = plug.get()
        except Exception:
            return default

        return default if value is None else value

    def _format_frame_range(self, startFrame, endFrame):
        return "%s-%s" % (int(startFrame), int(endFrame))

    def _refresh_guerilla_ui(self):
        guerilla = self._guerilla()

        for callback in (
            lambda: guerilla.Plug.flushinvalidation(),
            lambda: guerilla.refreshdocument(),
            lambda: guerilla.command.executebyshortname("Update"),
        ):
            try:
                callback()
            except Exception:
                pass

    def _pixmap_has_content(self, pixmap):
        if not pixmap or pixmap.isNull():
            return False

        image = pixmap.toImage().scaled(
            32, 18, Qt.IgnoreAspectRatio, Qt.FastTransformation
        )
        total = 0
        samples = 0
        for y in range(image.height()):
            for x in range(image.width()):
                color = QColor(image.pixel(x, y))
                total += color.red() + color.green() + color.blue()
                samples += 3

        return samples and (total / float(samples)) > 8

    def _current_scene_label(self):
        filename = self.getCurrentFileName(None)
        if not filename:
            return "Unsaved Guerilla Scene", ""

        label = os.path.splitext(os.path.basename(filename))[0]
        try:
            data = self.core.getScenefileData(filename)
        except Exception:
            data = {}

        if isinstance(data, dict):
            shot = data.get("hierarchy") or data.get("shot") or data.get("asset") or ""
        else:
            shot = ""

        return label, shot

    def _fallback_thumbnail(self, width=640, height=360):
        sceneLabel, shotLabel = self._current_scene_label()
        pixmap = QPixmap(width, height)
        pixmap.fill(QColor(48, 48, 48))

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.fillRect(0, 0, width, 42, QColor(36, 36, 36))
        painter.fillRect(0, height - 30, width, 30, QColor(39, 39, 39))
        painter.setPen(QColor(73, 73, 73))
        step = 40
        for x in range(-height, width, step):
            painter.drawLine(x, height, x + height, 42)

        painter.setPen(QColor(198, 122, 40))
        painter.setFont(QFont("Segoe UI", 24, QFont.Bold))
        painter.drawText(28, 105, "Guerilla Render")

        painter.setPen(QColor(226, 226, 226))
        painter.setFont(QFont("Segoe UI", 18, QFont.Bold))
        painter.drawText(28, 158, sceneLabel[:54])

        if shotLabel:
            painter.setPen(QColor(170, 170, 170))
            painter.setFont(QFont("Segoe UI", 13))
            painter.drawText(30, 193, shotLabel[:64])

        frameRange = self.getFrameRange(None)
        painter.setPen(QColor(198, 122, 40))
        painter.setFont(QFont("Segoe UI", 12, QFont.Bold))
        painter.drawText(
            30,
            height - 10,
            "Frames %s-%s" % (frameRange[0], frameRange[1]),
        )
        painter.end()
        return pixmap

    def _capture_blast_thumbnail(self, width=640, height=360):
        if "--nogui" in sys.argv:
            return None

        guerilla = self._guerilla()
        doc = self._document()
        folder = tempfile.mkdtemp(prefix="prism_guerilla_thumb_")
        output = os.path.join(folder, "thumbnail.png")

        try:
            frame = int(round(float(self._plug_value(doc.Time, doc.FirstFrame.get()))))
        except Exception:
            frame = 1

        try:
            guerilla.blast(
                width,
                height,
                output,
                None,
                frame,
                frame,
                1,
                int(round(float(self.getFPS(None) or 24))),
                80,
                "fullframe",
                True,
                1,
                False,
                True,
                True,
                True,
                False,
                False,
                False,
                "shaded",
                "",
                True,
            )
        except Exception:
            return None

        candidates = [output] + glob.glob(os.path.join(folder, "*.png"))
        for candidate in candidates:
            if not os.path.exists(candidate):
                continue

            pixmap = QPixmap(candidate)
            if self._pixmap_has_content(pixmap):
                return pixmap

        return None

    def _capture_screen_thumbnail(self):
        app = QApplication.instance()
        if not app:
            return None

        screen = app.primaryScreen()
        if not screen:
            return None

        pixmap = screen.grabWindow(0)
        if self._pixmap_has_content(pixmap):
            return pixmap

        return None

    def _ensure_doc_string_plug(self, name):
        guerilla = self._guerilla()
        doc = self._document()
        if doc.hasPlug(name):
            return getattr(doc, name)

        flags = getattr(guerilla.Plug, "Dynamic", 0)
        with guerilla.Modifier() as mod:
            return mod.createplug(
                doc,
                name,
                plugType="Plug",
                dataType="string",
                flags=flags,
                value="",
            )

    def _read_doc_string_plug(self, name):
        doc = self._document()
        if not doc.hasPlug(name):
            return None

        return self._plug_value(getattr(doc, name), "")

    def _write_doc_string_plug(self, name, value):
        guerilla = self._guerilla()
        plug = self._ensure_doc_string_plug(name)
        with guerilla.Modifier() as mod:
            mod.setplug(plug, value or "")

    def _delete_doc_plug(self, name):
        guerilla = self._guerilla()
        doc = self._document()
        if not doc.hasPlug(name):
            return

        with guerilla.Modifier() as mod:
            mod.deleteplug(getattr(doc, name))

    def _install_guerilla_commands(self):
        try:
            import PrismInit

            PrismInit.installGuerillaCommands()
        except ImportError:
            pass
        except Exception:
            traceback.print_exc()

    def _apply_prism_style(self):
        if not getattr(self.core, "uiAvailable", True):
            return

        try:
            from Prism_Guerilla_Theme import apply_guerilla_theme, install_callbacks

            apply_guerilla_theme()
            if not self.guerillaThemeInstalled:
                install_callbacks(self.core, plugin=self.plugin)
                self.guerillaThemeInstalled = True
        except Exception:
            traceback.print_exc()

    def _project_config_from_scene(self):
        filename = self.getCurrentFileName(None)
        if not filename:
            return None, None

        try:
            data = self.core.getScenefileData(filename)
        except Exception:
            traceback.print_exc()
            return None, None

        projectPath = data.get("project_path") if isinstance(data, dict) else None
        if not projectPath or not os.path.isdir(projectPath):
            return None, None

        try:
            configPath = self.core.configs.getProjectConfigPath(projectPath)
        except Exception:
            configPath = None

        if not configPath or not os.path.exists(configPath):
            for filename in ("pipeline.json", "pipeline.yml"):
                path = os.path.join(projectPath, "00_Pipeline", filename)
                if os.path.exists(path):
                    configPath = path
                    break

        if not configPath or not os.path.exists(configPath):
            return None, None

        return projectPath, configPath

    def _sync_project_from_scene(self):
        projectPath, configPath = self._project_config_from_scene()
        if not projectPath or not configPath:
            return

        if self._same_path(getattr(self.core, "projectPath", ""), projectPath):
            return

        oldSkipWarning = os.environ.get("PRISM_SKIP_PROJECT_PATH_WARNING")
        os.environ["PRISM_SKIP_PROJECT_PATH_WARNING"] = "1"
        try:
            self.core.changeProject(configPath)
        except Exception:
            traceback.print_exc()
        finally:
            if oldSkipWarning is None:
                os.environ.pop("PRISM_SKIP_PROJECT_PATH_WARNING", None)
            else:
                os.environ["PRISM_SKIP_PROJECT_PATH_WARNING"] = oldSkipWarning

    def _get_current_shot_range(self):
        filename = self.getCurrentFileName(None)
        if not filename:
            return None

        try:
            data = self.core.getScenefileData(filename)
        except Exception:
            traceback.print_exc()
            return None

        if not isinstance(data, dict) or data.get("type") != "shot":
            return None

        try:
            shotRange = self.core.entities.getShotRange(data)
        except Exception:
            traceback.print_exc()
            return None

        if (
            not isinstance(shotRange, (list, tuple))
            or len(shotRange) != 2
            or shotRange[0] in [None, ""]
            or shotRange[1] in [None, ""]
        ):
            return None

        return [int(round(float(shotRange[0]))), int(round(float(shotRange[1])))]

    def _sync_frame_range_from_shot(self):
        shotRange = self._get_current_shot_range()
        if not shotRange:
            return

        self.setFrameRange(None, shotRange[0], shotRange[1])

    @err_catcher(name=__name__)
    def onPluginsLoaded(self):
        self._apply_prism_style()

    @err_catcher(name=__name__)
    def startup(self, origin):
        if hasattr(origin, "timer"):
            origin.timer.stop()

        self._apply_prism_style()
        self._sync_project_from_scene()
        self._sync_frame_range_from_shot()

        if getattr(self.core, "uiAvailable", True) and QApplication.instance():
            origin.messageParent = QWidget()
            if self.core.useOnTop:
                origin.messageParent.setWindowFlags(
                    origin.messageParent.windowFlags() ^ Qt.WindowStaysOnTopHint
                )

        self._install_guerilla_commands()

        if hasattr(origin, "startAutosaveTimer"):
            origin.startAutosaveTimer()

    @err_catcher(name=__name__)
    def autosaveEnabled(self, origin):
        return False

    @err_catcher(name=__name__)
    def sceneOpen(self, origin):
        self._sync_project_from_scene()
        self._sync_frame_range_from_shot()

        if self.core.shouldAutosaveTimerRun():
            origin.startAutosaveTimer()

    @err_catcher(name=__name__)
    def getCurrentFileName(self, origin, path=True):
        filename = self._document().getfilename() or ""
        if not path and filename:
            filename = os.path.basename(filename)

        return filename

    @err_catcher(name=__name__)
    def getSceneExtension(self, origin):
        return self.sceneFormats[0]

    @err_catcher(name=__name__)
    def saveScene(self, origin, filepath=None, details={}):
        if filepath:
            folder = os.path.dirname(filepath)
            if folder and not os.path.exists(folder):
                os.makedirs(folder)

            return bool(self._document().save(filepath, warn=False))

        return bool(self._document().save())

    @err_catcher(name=__name__)
    def openScene(self, origin, filepath, force=False):
        result = bool(self._document().load(filepath, warn=not force))
        if result:
            self._sync_project_from_scene()
            self._sync_frame_range_from_shot()

        return result

    @err_catcher(name=__name__)
    def captureViewportThumbnail(self):
        for capture in (
            self._capture_blast_thumbnail,
            self._capture_screen_thumbnail,
            self._fallback_thumbnail,
        ):
            try:
                pixmap = capture()
            except Exception:
                traceback.print_exc()
                pixmap = None

            if self._pixmap_has_content(pixmap):
                return pixmap

        return None

    @err_catcher(name=__name__)
    def getImportPaths(self, origin):
        importData = self._read_doc_string_plug(self.IMPORTS_PLUG)
        return [importData] if importData else []

    @err_catcher(name=__name__)
    def getFrameRange(self, origin):
        doc = self._document()
        startFrame = int(round(float(self._plug_value(doc.FirstFrame, 1))))
        endFrame = int(round(float(self._plug_value(doc.LastFrame, 100))))
        return [startFrame, endFrame]

    @err_catcher(name=__name__)
    def setFrameRange(self, origin, startFrame, endFrame):
        guerilla = self._guerilla()
        doc = self._document()
        startFrame = int(round(float(startFrame)))
        endFrame = int(round(float(endFrame)))

        with guerilla.Modifier() as mod:
            mod.setplug(doc.FirstFrame, startFrame)
            mod.setplug(doc.LastFrame, endFrame)

            try:
                currentTime = float(self._plug_value(doc.Time, startFrame))
                if currentTime < startFrame or currentTime > endFrame:
                    mod.setplug(doc.Time, startFrame)
            except Exception:
                pass

            frameRange = self._format_frame_range(startFrame, endFrame)
            prefs = getattr(doc, "Preferences", None)
            if prefs and hasattr(prefs, "RenderRange"):
                try:
                    mod.setplug(prefs.RenderRange, frameRange)
                except Exception:
                    pass

            try:
                renderPasses = list(doc.children("RenderPass", recursive=True))
            except Exception:
                renderPasses = []

            for renderPass in renderPasses:
                try:
                    mod.setplug(
                        renderPass.RenderRange,
                        frameRange,
                    )
                except Exception:
                    pass

        self._refresh_guerilla_ui()

    @err_catcher(name=__name__)
    def getFPS(self, origin):
        prefs = getattr(self._document(), "Preferences", None)
        if prefs and hasattr(prefs, "FrameRate"):
            return self._plug_value(prefs.FrameRate, 24)

        return 24

    @err_catcher(name=__name__)
    def setFPS(self, origin, fps):
        guerilla = self._guerilla()
        prefs = getattr(self._document(), "Preferences", None)
        if prefs and hasattr(prefs, "FrameRate"):
            with guerilla.Modifier() as mod:
                mod.setplug(prefs.FrameRate, float(fps))

    @err_catcher(name=__name__)
    def getAppVersion(self, origin):
        try:
            return str(self._guerilla().lua.globals().GAVersion)
        except Exception:
            return "2.4"

    @err_catcher(name=__name__)
    def getProgramVersion(self, origin):
        return self.getAppVersion(origin)

    @err_catcher(name=__name__)
    def getCurrentSceneFiles(self, origin):
        curFileName = self.core.getCurrentFileName()
        return [curFileName] if curFileName else []

    @err_catcher(name=__name__)
    def getCamNodes(self, origin, cur=False):
        guerilla = self._guerilla()
        cameras = []
        try:
            cameras = list(guerilla.Document().children("Camera", recursive=True))
        except Exception:
            cameras = []

        if cur:
            cameras = ["Current View"] + cameras

        return cameras

    @err_catcher(name=__name__)
    def getCamName(self, origin, handle):
        if handle == "Current View":
            return handle

        return getattr(handle, "name", str(handle))

    @err_catcher(name=__name__)
    def isNodeValid(self, origin, handle):
        return handle is not None

    @err_catcher(name=__name__)
    def getNodeName(self, origin, node):
        return getattr(node, "name", str(node))

    @err_catcher(name=__name__)
    def sm_export_startup(self, origin):
        pass

    @err_catcher(name=__name__)
    def sm_export_preExecute(self, origin, startFrame, endFrame):
        return []

    @err_catcher(name=__name__)
    def sm_render_startup(self, origin):
        pass

    @err_catcher(name=__name__)
    def sm_render_getRenderLayer(self, origin):
        return []

    @err_catcher(name=__name__)
    def sm_render_refreshPasses(self, origin):
        pass

    @err_catcher(name=__name__)
    def getCurrentRenderer(self, origin):
        return "Guerilla"

    @err_catcher(name=__name__)
    def sm_render_getRenderPasses(self, origin):
        return []

    @err_catcher(name=__name__)
    def sm_render_preExecute(self, origin):
        return []

    @err_catcher(name=__name__)
    def sm_render_preSubmit(self, origin, rSettings):
        pass

    @err_catcher(name=__name__)
    def sm_render_startLocalRender(self, origin, outputName, rSettings):
        return "Local Guerilla rendering is not implemented in this plugin version."

    @err_catcher(name=__name__)
    def sm_import_importToApp(self, origin, doImport, update, impFileName):
        return {"result": False, "doImport": doImport}

    @err_catcher(name=__name__)
    def sm_playblast_startup(self, origin):
        frange = self.getFrameRange(origin)
        origin.sp_rangeStart.setValue(frange[0])
        origin.sp_rangeEnd.setValue(frange[1])

    @err_catcher(name=__name__)
    def sm_playblast_preExecute(self, origin):
        return []

    @err_catcher(name=__name__)
    def sm_readStates(self, origin):
        return self._read_doc_string_plug(self.STATE_PLUG)

    @err_catcher(name=__name__)
    def sm_saveStates(self, origin, buf):
        self._write_doc_string_plug(self.STATE_PLUG, buf)

    @err_catcher(name=__name__)
    def sm_deleteStates(self, origin):
        self._delete_doc_plug(self.STATE_PLUG)
        self._delete_doc_plug(self.IMPORTS_PLUG)

    @err_catcher(name=__name__)
    def sm_saveImports(self, origin, importPaths):
        self._write_doc_string_plug(self.IMPORTS_PLUG, importPaths)

    @err_catcher(name=__name__)
    def sm_getExternalFiles(self, origin):
        return [[], []]

    @err_catcher(name=__name__)
    def sm_createRenderPressed(self, origin):
        origin.createPressed("Render")
