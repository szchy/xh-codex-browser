from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


APP_NAME = "XH-CODEX浏览器"
BROWSER_EXE = "XH-CODEX-Browser.exe"
SETUP_COPY_NAME = "XH-CODEX Installer.exe"
MANIFEST_NAME = "install_manifest.json"
START_MENU_FOLDER_NAME = APP_NAME
DESKTOP_BROWSER_SHORTCUT = f"{APP_NAME}.lnk"
DESKTOP_UNINSTALL_SHORTCUT = f"卸载 {APP_NAME}.lnk"
START_MENU_BROWSER_SHORTCUT = f"{APP_NAME}.lnk"
START_MENU_UNINSTALL_SHORTCUT = f"卸载 {APP_NAME}.lnk"


def base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS"))
    return Path(__file__).resolve().parent


def app_icon_path() -> Path:
    return base_dir() / "assets" / "xh2_star.ico"


def payload_zip_path() -> Path:
    return base_dir() / "payload" / "browser_payload.zip"


def default_install_dir() -> Path:
    root = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
    return root / "Programs" / "XH-CODEX Browser"


def desktop_dir() -> Path:
    return Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Desktop"


def start_menu_dir() -> Path:
    return Path(os.environ.get("APPDATA", str(Path.home()))) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / START_MENU_FOLDER_NAME


def ps_quote(value: str) -> str:
    return value.replace("'", "''")


def run_powershell(script: str) -> None:
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        check=True,
    )


def create_shortcut(
    shortcut_path: Path,
    target_path: Path,
    arguments: str = "",
    working_dir: Path | None = None,
    icon_path: Path | None = None,
) -> None:
    shortcut_path.parent.mkdir(parents=True, exist_ok=True)
    workdir = working_dir or target_path.parent
    icon = icon_path or target_path
    script = f"""
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut('{ps_quote(str(shortcut_path))}')
    $shortcut.TargetPath = '{ps_quote(str(target_path))}'
    $shortcut.Arguments = '{ps_quote(arguments)}'
    $shortcut.WorkingDirectory = '{ps_quote(str(workdir))}'
    $shortcut.IconLocation = '{ps_quote(str(icon))}'
    $shortcut.Save()
    """
    run_powershell(script)


def write_manifest(target_dir: Path) -> dict[str, str]:
    manifest = {
        "install_dir": str(target_dir),
        "browser_exe": BROWSER_EXE,
        "setup_copy": SETUP_COPY_NAME,
        "desktop_browser_shortcut": str(desktop_dir() / DESKTOP_BROWSER_SHORTCUT),
        "desktop_uninstall_shortcut": str(desktop_dir() / DESKTOP_UNINSTALL_SHORTCUT),
        "start_menu_browser_shortcut": str(start_menu_dir() / START_MENU_BROWSER_SHORTCUT),
        "start_menu_uninstall_shortcut": str(start_menu_dir() / START_MENU_UNINSTALL_SHORTCUT),
        "start_menu_folder": str(start_menu_dir()),
    }
    (target_dir / MANIFEST_NAME).write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def read_manifest(target_dir: Path) -> dict[str, str]:
    path = target_dir / MANIFEST_NAME
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return write_manifest(target_dir)


def build_uninstall_args(target_dir: Path) -> str:
    return f'--uninstall --target "{target_dir}"'


def apply_window_style(widget: QWidget) -> None:
    widget.setStyleSheet(
        """
        QWidget {
            background: #eef7ff;
            color: #17344e;
            font-family: "Segoe UI", "Microsoft YaHei UI";
            font-size: 13px;
        }
        QLineEdit, QTextEdit {
            background: white;
            border: 1px solid #9bc9f0;
            border-radius: 10px;
            padding: 8px 10px;
        }
        QPushButton {
            background: #7ebcf3;
            color: #0b2a43;
            border: 0;
            border-radius: 10px;
            padding: 8px 14px;
            font-weight: 700;
        }
        QPushButton:hover {
            background: #9fd1fb;
        }
        QCheckBox {
            spacing: 8px;
        }
        """
    )
    if app_icon_path().exists():
        widget.setWindowIcon(QIcon(str(app_icon_path())))


class InstallerWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} 安装程序")
        self.resize(760, 470)
        apply_window_style(self)

        self.install_path = QLineEdit(str(default_install_dir()))
        browse_button = QPushButton("选择...")
        browse_button.clicked.connect(self.pick_install_path)

        path_row = QHBoxLayout()
        path_row.addWidget(self.install_path)
        path_row.addWidget(browse_button)

        self.desktop_browser = QCheckBox("创建桌面浏览器快捷方式")
        self.desktop_browser.setChecked(True)
        self.startmenu_browser = QCheckBox("创建开始菜单浏览器快捷方式")
        self.startmenu_browser.setChecked(True)
        self.desktop_uninstall = QCheckBox("创建桌面卸载快捷方式")
        self.desktop_uninstall.setChecked(True)
        self.startmenu_uninstall = QCheckBox("创建开始菜单卸载快捷方式")
        self.startmenu_uninstall.setChecked(True)
        self.launch_after = QCheckBox("安装完成后立即启动")
        self.launch_after.setChecked(True)

        summary = QTextEdit()
        summary.setReadOnly(True)
        summary.setPlainText(
            "将安装 XH-CODEX 浏览器。\n\n"
            "安装器支持：\n"
            "1. 自定义安装目录\n"
            "2. 开始菜单快捷方式\n"
            "3. 桌面快捷方式\n"
            "4. 桌面卸载入口\n"
            "5. 开始菜单卸载入口"
        )

        form = QFormLayout()
        form.addRow("安装位置", path_row)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("开始安装")
        buttons.button(QDialogButtonBox.Cancel).setText("取消")
        buttons.accepted.connect(self.install)
        buttons.rejected.connect(self.close)

        layout = QVBoxLayout(self)
        title = QLabel("欢迎使用 XH-CODEX 浏览器安装程序")
        title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0e2e4a;")
        layout.addWidget(title)
        layout.addWidget(summary)
        layout.addLayout(form)
        layout.addWidget(self.desktop_browser)
        layout.addWidget(self.startmenu_browser)
        layout.addWidget(self.desktop_uninstall)
        layout.addWidget(self.startmenu_uninstall)
        layout.addWidget(self.launch_after)
        layout.addStretch(1)
        layout.addWidget(buttons)

    def pick_install_path(self) -> None:
        directory = QFileDialog.getExistingDirectory(self, "选择安装位置", self.install_path.text())
        if directory:
            self.install_path.setText(directory)

    def install(self) -> None:
        target_dir = Path(self.install_path.text().strip())
        payload = payload_zip_path()
        if not payload.exists():
            QMessageBox.critical(self, APP_NAME, f"安装载荷缺失：{payload}")
            return

        if target_dir.exists() and any(target_dir.iterdir()):
            browser_marker = target_dir / BROWSER_EXE
            if not browser_marker.exists():
                QMessageBox.warning(self, APP_NAME, "目标目录不是空目录，也不是现有的 XH-CODEX 安装目录，请选择其他位置。")
                return
            reply = QMessageBox.question(self, APP_NAME, "检测到现有安装，是否覆盖安装？")
            if reply != QMessageBox.Yes:
                return
            shutil.rmtree(target_dir, ignore_errors=True)

        target_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(payload, "r") as archive:
            archive.extractall(target_dir)

        if getattr(sys, "frozen", False):
            shutil.copy2(Path(sys.executable), target_dir / SETUP_COPY_NAME)

        manifest = write_manifest(target_dir)
        browser_path = target_dir / BROWSER_EXE
        setup_copy = target_dir / SETUP_COPY_NAME
        icon_path = browser_path

        if self.desktop_browser.isChecked():
            create_shortcut(Path(manifest["desktop_browser_shortcut"]), browser_path, working_dir=target_dir, icon_path=icon_path)
        if self.startmenu_browser.isChecked():
            create_shortcut(Path(manifest["start_menu_browser_shortcut"]), browser_path, working_dir=target_dir, icon_path=icon_path)
        if self.desktop_uninstall.isChecked() and setup_copy.exists():
            create_shortcut(
                Path(manifest["desktop_uninstall_shortcut"]),
                setup_copy,
                arguments=build_uninstall_args(target_dir),
                working_dir=target_dir,
                icon_path=icon_path,
            )
        if self.startmenu_uninstall.isChecked() and setup_copy.exists():
            create_shortcut(
                Path(manifest["start_menu_uninstall_shortcut"]),
                setup_copy,
                arguments=build_uninstall_args(target_dir),
                working_dir=target_dir,
                icon_path=icon_path,
            )

        QMessageBox.information(self, APP_NAME, f"安装完成。\n\n安装位置：{target_dir}")
        if self.launch_after.isChecked() and browser_path.exists():
            os.startfile(str(browser_path))
        self.close()


class UninstallWindow(QDialog):
    def __init__(self, target_dir: Path):
        super().__init__()
        self.target_dir = target_dir
        self.setWindowTitle(f"卸载 {APP_NAME}")
        self.resize(620, 230)
        apply_window_style(self)

        message = QLabel(f"将从以下目录卸载 {APP_NAME}：\n{target_dir}")
        message.setWordWrap(True)
        message.setTextInteractionFlags(Qt.TextSelectableByMouse)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("开始卸载")
        buttons.button(QDialogButtonBox.Cancel).setText("取消")
        buttons.accepted.connect(self.uninstall)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(message)
        layout.addStretch(1)
        layout.addWidget(buttons)

    def uninstall(self) -> None:
        manifest = read_manifest(self.target_dir)
        cleanup_script = Path(tempfile.gettempdir()) / f"xh_codex_uninstall_{uuid.uuid4().hex}.bat"
        cleanup_script.write_text(
            "\n".join(
                [
                    "@echo off",
                    "timeout /t 2 /nobreak >nul",
                    f'del /f /q "{manifest["desktop_browser_shortcut"]}" 2>nul',
                    f'del /f /q "{manifest["desktop_uninstall_shortcut"]}" 2>nul',
                    f'del /f /q "{manifest["start_menu_browser_shortcut"]}" 2>nul',
                    f'del /f /q "{manifest["start_menu_uninstall_shortcut"]}" 2>nul',
                    f'rmdir /s /q "{manifest["start_menu_folder"]}" 2>nul',
                    f'rmdir /s /q "{self.target_dir}" 2>nul',
                    'del /f /q "%~f0"',
                ]
            ),
            encoding="utf-8",
        )
        subprocess.Popen(["cmd", "/c", str(cleanup_script)], creationflags=0x08000000)
        QMessageBox.information(self, APP_NAME, "卸载任务已开始。程序退出后将删除文件和快捷方式。")
        self.accept()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--target", default="")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    app = QApplication(sys.argv)
    app.setApplicationName(f"{APP_NAME} Installer")
    if args.uninstall:
        target_dir = Path(args.target or Path(sys.executable).resolve().parent)
        window = UninstallWindow(target_dir)
    else:
        window = InstallerWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
