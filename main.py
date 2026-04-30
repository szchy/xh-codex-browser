from __future__ import annotations

import base64
import ctypes
import hashlib
import html
import json
import os
import re
import secrets
import sys
import uuid
from copy import deepcopy
from ctypes import wintypes
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, quote_plus, urlsplit

from PySide6.QtCore import QStandardPaths, QStringListModel, QTimer, Qt, QUrl, Signal
from PySide6.QtGui import QAction, QCloseEvent, QDesktopServices, QIcon, QKeySequence, QShortcut
from PySide6.QtWebEngineCore import (
    QWebEngineDownloadRequest,
    QWebEnginePage,
    QWebEngineProfile,
    QWebEngineSettings,
    QWebEngineUrlRequestInterceptor,
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QCompleter,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QStatusBar,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QToolBar,
    QVBoxLayout,
    QWidget,
)


APP_NAME = "XH-CODEX浏览器"
APP_DIR_NAME = "XH-CODEX-Browser"
LIGHT_BLUE = "#d9efff"
LIGHT_BLUE_DARK = "#7ebcf3"
DEFAULT_SETTINGS = {
    "homepage": "https://www.baidu.com",
    "search_template": "https://www.baidu.com/s?wd={query}",
    "language": "zh-CN",
    "first_run_completed": False,
}

APP_VERSION = "0.4.0"
LANGUAGE_OPTIONS = [
    ("zh-CN", "简体中文"),
    ("en-US", "English (US)"),
    ("fr-FR", "Français"),
    ("en-GB", "English (UK)"),
    ("ru-RU", "Русский"),
]

APP_NAME = "XH-CODEX浏览器"
APP_VERSION = "0.5.0"
DEFAULT_SETTINGS.update(
    {
        "theme": "sky",
        "default_zoom": 100,
        "recently_closed_tabs": [],
        "master_password_blob": "",
        "bookmark_bar_visible": True,
        "session_restore_enabled": True,
        "saved_session": [],
        "saved_session_index": 0,
        "command_palette_enabled": True,
        "startup_locked": True,
    }
)
LANGUAGE_OPTIONS = [
    ("zh-CN", "简体中文"),
    ("en-US", "English (US)"),
    ("fr-FR", "Français"),
    ("en-GB", "English (UK)"),
    ("ru-RU", "Русский"),
]

THEMES = {
    "sky": {
        "label": "Sky",
        "window": "#eef7ff",
        "menu": "#d9efff",
        "menu_hover": "#c4e4ff",
        "toolbar": "#d9efff",
        "toolbar_border": "#a6d3fb",
        "field_border": "#9bc9f0",
        "button": "#7ebcf3",
        "button_hover": "#9fd1fb",
        "button_text": "#0b2a43",
        "tab": "#d8eeff",
        "tab_border": "#a2cff6",
        "tab_selected": "#ffffff",
        "text": "#17344e",
    },
    "paper": {
        "label": "Paper",
        "window": "#fbf7ef",
        "menu": "#f4e5c8",
        "menu_hover": "#ebd8b2",
        "toolbar": "#f4e5c8",
        "toolbar_border": "#d8bb83",
        "field_border": "#d1b47d",
        "button": "#d8bb83",
        "button_hover": "#e4c997",
        "button_text": "#4c3520",
        "tab": "#f7ecd8",
        "tab_border": "#d6bc8b",
        "tab_selected": "#fffdf8",
        "text": "#4d3724",
    },
    "graphite": {
        "label": "Graphite",
        "window": "#1e232a",
        "menu": "#2b323c",
        "menu_hover": "#3b4552",
        "toolbar": "#2b323c",
        "toolbar_border": "#556171",
        "field_border": "#5f6c7d",
        "button": "#6aa7ff",
        "button_hover": "#89b9ff",
        "button_text": "#0d1520",
        "tab": "#343d49",
        "tab_border": "#5a6778",
        "tab_selected": "#1f2630",
        "text": "#eef4ff",
    },
}

TRANSLATIONS = {
    "zh-CN": {
        "menu_file": "文件",
        "menu_navigate": "浏览",
        "menu_history": "历史",
        "menu_bookmarks": "收藏",
        "menu_downloads": "下载",
        "menu_passwords": "密码",
        "menu_settings": "设置",
        "new_tab": "新建标签页",
        "close_tab": "关闭标签页",
        "exit": "退出",
        "back": "后退",
        "forward": "前进",
        "refresh": "刷新",
        "home": "首页",
        "open_history": "打开历史记录",
        "clear_history": "清空历史记录",
        "open_downloads": "打开下载管理",
        "open_download_folder": "打开下载目录",
        "save_current_password": "保存当前站点密码",
        "manage_passwords": "管理密码",
        "open_settings": "打开 xh://settings",
        "edit_basics": "编辑基础设置",
        "bookmark": "加收藏",
        "settings": "设置",
        "navigation": "导航",
        "address_placeholder": "输入网址或搜索内容",
        "status_load_complete": "页面加载完成",
        "status_load_failed": "页面加载失败",
        "status_settings_saved": "设置已保存",
        "status_bookmark_added": "已加入收藏",
        "status_bookmarks_updated": "收藏已更新",
        "status_passwords_updated": "密码库已更新",
        "status_password_saved": "站点密码已保存",
        "status_history_cleared": "历史记录已清空",
        "status_download_started": "下载已开始：{name}",
        "status_download_finished": "下载状态：{status} - {name}",
        "dialog_manage_history": "历史记录",
        "dialog_manage_downloads": "下载管理",
        "dialog_manage_bookmarks": "收藏管理",
        "dialog_manage_passwords": "密码管理",
        "action_done": "完成",
        "action_add": "新增",
        "action_edit": "编辑",
        "action_open": "打开",
        "action_delete": "删除",
        "action_clear": "清空",
        "action_open_source": "打开来源",
        "action_open_folder": "打开文件夹",
        "settings_intro": "输入 xh://settings 即可打开这里。",
        "settings_language": "语言",
        "settings_homepage": "首页",
        "settings_search": "搜索模板",
        "settings_bookmarks": "收藏数量",
        "settings_passwords": "密码数量",
        "settings_history": "历史数量",
        "settings_downloads": "下载数量",
        "settings_open_home": "打开首页",
        "settings_edit_general": "编辑首页和搜索",
        "settings_manage_bookmarks": "管理收藏",
        "settings_manage_passwords": "管理密码",
        "settings_manage_history": "历史记录",
        "settings_manage_downloads": "下载管理",
        "go_title": "欢迎来到 XH-CODEX 浏览器",
        "go_subtitle": "一个以网站访问为优先、界面轻量、支持本地收藏与密码库的最小浏览器。",
        "go_features": "你现在可以直接输入 xh://settings、xh://gomoku 和常见网址开始使用。",
        "go_release_title": "版本迭代",
        "gomoku_title": "离线五子棋",
        "gomoku_subtitle": "无需网络，双人轮流落子。黑子先手，先连成五子获胜。",
        "gomoku_restart": "重新开始",
        "gomoku_back": "返回 xh://go",
        "error_title": "网页打不开",
        "error_subtitle": "当前网络不可用，或者该页面暂时无法访问。",
        "error_retry": "重试这个网址",
        "error_gomoku": "无聊？玩玩五子棋吧！",
        "error_settings": "或者打开设置页",
        "unimplemented_internal": "暂未实现的内部页面：{url}",
        "tab_new": "新标签页",
        "history_empty": "暂无历史记录",
        "downloads_empty": "暂无下载记录",
        "bookmarks_empty": "暂无收藏",
        "passwords_empty": "暂无密码记录",
    },
    "en-US": {
        "menu_file": "File",
        "menu_navigate": "Navigate",
        "menu_history": "History",
        "menu_bookmarks": "Bookmarks",
        "menu_downloads": "Downloads",
        "menu_passwords": "Passwords",
        "menu_settings": "Settings",
        "new_tab": "New Tab",
        "close_tab": "Close Tab",
        "exit": "Exit",
        "back": "Back",
        "forward": "Forward",
        "refresh": "Refresh",
        "home": "Home",
        "open_history": "Open History",
        "clear_history": "Clear History",
        "open_downloads": "Open Downloads",
        "open_download_folder": "Open Download Folder",
        "save_current_password": "Save Current Site Password",
        "manage_passwords": "Manage Passwords",
        "open_settings": "Open xh://settings",
        "edit_basics": "Edit Basics",
        "bookmark": "Bookmark",
        "settings": "Settings",
        "navigation": "Navigation",
        "address_placeholder": "Enter a URL or search query",
        "status_load_complete": "Page loaded",
        "status_load_failed": "Page failed to load",
        "status_settings_saved": "Settings saved",
        "status_bookmark_added": "Bookmark added",
        "status_bookmarks_updated": "Bookmarks updated",
        "status_passwords_updated": "Passwords updated",
        "status_password_saved": "Password saved",
        "status_history_cleared": "History cleared",
        "status_download_started": "Download started: {name}",
        "status_download_finished": "Download status: {status} - {name}",
        "dialog_manage_history": "History",
        "dialog_manage_downloads": "Downloads",
        "dialog_manage_bookmarks": "Bookmarks",
        "dialog_manage_passwords": "Passwords",
        "action_done": "Done",
        "action_add": "Add",
        "action_edit": "Edit",
        "action_open": "Open",
        "action_delete": "Delete",
        "action_clear": "Clear",
        "action_open_source": "Open Source",
        "action_open_folder": "Open Folder",
        "settings_intro": "Type xh://settings to open this page.",
        "settings_language": "Language",
        "settings_homepage": "Homepage",
        "settings_search": "Search Template",
        "settings_bookmarks": "Bookmarks",
        "settings_passwords": "Passwords",
        "settings_history": "History",
        "settings_downloads": "Downloads",
        "settings_open_home": "Open Homepage",
        "settings_edit_general": "Edit Homepage and Search",
        "settings_manage_bookmarks": "Manage Bookmarks",
        "settings_manage_passwords": "Manage Passwords",
        "settings_manage_history": "History",
        "settings_manage_downloads": "Downloads",
        "go_title": "Welcome to XH-CODEX Browser",
        "go_subtitle": "A lightweight browser focused on website access, local bookmarks, and a simple password vault.",
        "go_features": "Start with xh://settings, xh://gomoku, or any normal website.",
        "go_release_title": "Release Notes",
        "gomoku_title": "Offline Gomoku",
        "gomoku_subtitle": "No network required. Two local players take turns. Black moves first.",
        "gomoku_restart": "Restart",
        "gomoku_back": "Back to xh://go",
        "error_title": "This page cannot be opened",
        "error_subtitle": "Your network is unavailable, or the page is temporarily unreachable.",
        "error_retry": "Retry this address",
        "error_gomoku": "Bored? Play Gomoku instead.",
        "error_settings": "Or open settings",
        "unimplemented_internal": "Internal page not implemented: {url}",
        "tab_new": "New Tab",
        "history_empty": "No history yet",
        "downloads_empty": "No downloads yet",
        "bookmarks_empty": "No bookmarks yet",
        "passwords_empty": "No saved passwords yet",
    },
    "en-GB": {},
    "fr-FR": {
        "menu_file": "Fichier",
        "menu_navigate": "Navigation",
        "menu_history": "Historique",
        "menu_bookmarks": "Favoris",
        "menu_downloads": "Téléchargements",
        "menu_passwords": "Mots de passe",
        "menu_settings": "Paramètres",
        "new_tab": "Nouvel onglet",
        "close_tab": "Fermer l'onglet",
        "exit": "Quitter",
        "back": "Retour",
        "forward": "Avancer",
        "refresh": "Actualiser",
        "home": "Accueil",
        "open_history": "Ouvrir l'historique",
        "clear_history": "Effacer l'historique",
        "open_downloads": "Ouvrir les téléchargements",
        "open_download_folder": "Ouvrir le dossier de téléchargement",
        "save_current_password": "Enregistrer le mot de passe du site",
        "manage_passwords": "Gérer les mots de passe",
        "open_settings": "Ouvrir xh://settings",
        "edit_basics": "Modifier les bases",
        "bookmark": "Favori",
        "settings": "Paramètres",
        "navigation": "Navigation",
        "address_placeholder": "Saisissez une URL ou une recherche",
        "status_load_complete": "Page chargée",
        "status_load_failed": "Échec du chargement",
        "status_settings_saved": "Paramètres enregistrés",
        "status_bookmark_added": "Favori ajouté",
        "status_bookmarks_updated": "Favoris mis à jour",
        "status_passwords_updated": "Mots de passe mis à jour",
        "status_password_saved": "Mot de passe enregistré",
        "status_history_cleared": "Historique effacé",
        "status_download_started": "Téléchargement lancé : {name}",
        "status_download_finished": "État du téléchargement : {status} - {name}",
        "dialog_manage_history": "Historique",
        "dialog_manage_downloads": "Téléchargements",
        "dialog_manage_bookmarks": "Favoris",
        "dialog_manage_passwords": "Mots de passe",
        "action_done": "Terminer",
        "action_add": "Ajouter",
        "action_edit": "Modifier",
        "action_open": "Ouvrir",
        "action_delete": "Supprimer",
        "action_clear": "Effacer",
        "action_open_source": "Ouvrir la source",
        "action_open_folder": "Ouvrir le dossier",
        "settings_intro": "Saisissez xh://settings pour ouvrir cette page.",
        "settings_language": "Langue",
        "settings_homepage": "Page d'accueil",
        "settings_search": "Modèle de recherche",
        "settings_bookmarks": "Favoris",
        "settings_passwords": "Mots de passe",
        "settings_history": "Historique",
        "settings_downloads": "Téléchargements",
        "settings_open_home": "Ouvrir l'accueil",
        "settings_edit_general": "Modifier l'accueil et la recherche",
        "settings_manage_bookmarks": "Gérer les favoris",
        "settings_manage_passwords": "Gérer les mots de passe",
        "settings_manage_history": "Historique",
        "settings_manage_downloads": "Téléchargements",
        "go_title": "Bienvenue dans XH-CODEX Browser",
        "go_subtitle": "Un navigateur léger centré sur l'accès au web, les favoris locaux et un coffre simple.",
        "go_features": "Commencez avec xh://settings, xh://gomoku ou n'importe quel site web.",
        "go_release_title": "Évolution des versions",
        "gomoku_title": "Gomoku hors ligne",
        "gomoku_subtitle": "Pas de réseau requis. Deux joueurs locaux jouent à tour de rôle.",
        "gomoku_restart": "Recommencer",
        "gomoku_back": "Retour à xh://go",
        "error_title": "Impossible d'ouvrir la page",
        "error_subtitle": "Le réseau est indisponible ou la page n'est pas accessible pour le moment.",
        "error_retry": "Réessayer cette adresse",
        "error_gomoku": "Vous vous ennuyez ? Jouez au Gomoku.",
        "error_settings": "Ou ouvrez les paramètres",
        "unimplemented_internal": "Page interne non implémentée : {url}",
        "tab_new": "Nouvel onglet",
        "history_empty": "Aucun historique",
        "downloads_empty": "Aucun téléchargement",
        "bookmarks_empty": "Aucun favori",
        "passwords_empty": "Aucun mot de passe",
    },
    "ru-RU": {
        "menu_file": "Файл",
        "menu_navigate": "Навигация",
        "menu_history": "История",
        "menu_bookmarks": "Закладки",
        "menu_downloads": "Загрузки",
        "menu_passwords": "Пароли",
        "menu_settings": "Настройки",
        "new_tab": "Новая вкладка",
        "close_tab": "Закрыть вкладку",
        "exit": "Выход",
        "back": "Назад",
        "forward": "Вперёд",
        "refresh": "Обновить",
        "home": "Домой",
        "open_history": "Открыть историю",
        "clear_history": "Очистить историю",
        "open_downloads": "Открыть загрузки",
        "open_download_folder": "Открыть папку загрузок",
        "save_current_password": "Сохранить пароль сайта",
        "manage_passwords": "Управление паролями",
        "open_settings": "Открыть xh://settings",
        "edit_basics": "Базовые настройки",
        "bookmark": "В закладки",
        "settings": "Настройки",
        "navigation": "Навигация",
        "address_placeholder": "Введите адрес или поисковый запрос",
        "status_load_complete": "Страница загружена",
        "status_load_failed": "Не удалось загрузить страницу",
        "status_settings_saved": "Настройки сохранены",
        "status_bookmark_added": "Закладка добавлена",
        "status_bookmarks_updated": "Закладки обновлены",
        "status_passwords_updated": "Пароли обновлены",
        "status_password_saved": "Пароль сохранён",
        "status_history_cleared": "История очищена",
        "status_download_started": "Загрузка началась: {name}",
        "status_download_finished": "Статус загрузки: {status} - {name}",
        "dialog_manage_history": "История",
        "dialog_manage_downloads": "Загрузки",
        "dialog_manage_bookmarks": "Закладки",
        "dialog_manage_passwords": "Пароли",
        "action_done": "Готово",
        "action_add": "Добавить",
        "action_edit": "Изменить",
        "action_open": "Открыть",
        "action_delete": "Удалить",
        "action_clear": "Очистить",
        "action_open_source": "Открыть источник",
        "action_open_folder": "Открыть папку",
        "settings_intro": "Введите xh://settings, чтобы открыть эту страницу.",
        "settings_language": "Язык",
        "settings_homepage": "Домашняя страница",
        "settings_search": "Шаблон поиска",
        "settings_bookmarks": "Закладки",
        "settings_passwords": "Пароли",
        "settings_history": "История",
        "settings_downloads": "Загрузки",
        "settings_open_home": "Открыть домашнюю страницу",
        "settings_edit_general": "Изменить домашнюю страницу и поиск",
        "settings_manage_bookmarks": "Управление закладками",
        "settings_manage_passwords": "Управление паролями",
        "settings_manage_history": "История",
        "settings_manage_downloads": "Загрузки",
        "go_title": "Добро пожаловать в XH-CODEX Browser",
        "go_subtitle": "Лёгкий браузер с упором на доступ к сайтам, локальные закладки и простое хранилище паролей.",
        "go_features": "Начните с xh://settings, xh://gomoku или любого обычного сайта.",
        "go_release_title": "История версий",
        "gomoku_title": "Офлайн гомоку",
        "gomoku_subtitle": "Сеть не нужна. Два игрока по очереди ставят камни.",
        "gomoku_restart": "Начать заново",
        "gomoku_back": "Назад к xh://go",
        "error_title": "Не удалось открыть страницу",
        "error_subtitle": "Сеть недоступна, либо страница временно не отвечает.",
        "error_retry": "Повторить попытку",
        "error_gomoku": "Скучно? Сыграйте в гомоку.",
        "error_settings": "Или откройте настройки",
        "unimplemented_internal": "Внутренняя страница не реализована: {url}",
        "tab_new": "Новая вкладка",
        "history_empty": "История пуста",
        "downloads_empty": "Загрузок нет",
        "bookmarks_empty": "Закладок нет",
        "passwords_empty": "Паролей нет",
    },
}
TRANSLATIONS["en-GB"] = dict(TRANSLATIONS["en-US"])

EXTRA_TRANSLATIONS = {
    "zh-CN": {
        "field_title": "标题",
        "field_url": "网址",
        "field_group": "分组",
        "field_site": "站点",
        "field_username": "用户名",
        "field_password": "密码",
        "field_notes": "备注",
        "field_visited_at": "访问时间",
        "field_file": "文件",
        "field_status": "状态",
        "field_progress": "进度",
        "field_path": "保存位置",
        "field_search": "搜索",
        "field_created_at": "创建时间",
        "all_groups": "全部分组",
        "default_group": "默认分组",
        "action_import": "导入",
        "action_export": "导出",
        "action_retry": "重试",
        "action_open_file": "打开文件",
        "action_restore": "恢复",
        "action_zoom_in": "放大",
        "action_zoom_out": "缩小",
        "action_zoom_reset": "重置缩放",
        "action_reader": "阅读模式",
        "action_reader_exit": "退出阅读模式",
        "action_clear_finished": "清理已完成",
        "menu_view": "查看",
        "restore_last_tab": "恢复最近关闭标签页",
        "recent_tabs": "最近关闭",
        "no_recent_tabs": "没有最近关闭的标签页",
        "settings_theme": "主题",
        "settings_zoom": "默认缩放",
        "settings_reader": "阅读模式",
        "settings_recent_tabs": "最近关闭标签页",
        "settings_restore_last_tab": "恢复上一个关闭标签页",
        "settings_toggle_reader": "切换当前页阅读模式",
        "settings_open_download_folder": "打开下载目录",
        "settings_bookmark_groups": "书签分组",
        "theme_sky": "浅蓝",
        "theme_paper": "纸页",
        "theme_graphite": "石墨",
        "status_theme_changed": "主题已切换",
        "status_zoom_changed": "缩放已更新：{percent}%",
        "status_tab_restored": "已恢复最近关闭的标签页",
        "status_passwords_imported": "密码已导入：{count} 条",
        "status_passwords_exported": "密码已导出：{count} 条",
        "status_reader_ready": "阅读模式已开启",
        "status_reader_closed": "已退出阅读模式",
        "reader_title": "阅读模式",
        "reader_back": "返回原网页",
        "reader_refresh": "重新提取",
        "reader_empty": "当前页面没有提取到适合阅读的正文。",
        "message_invalid_url": "请输入网址。",
        "message_password_origin_required": "站点和密码不能为空。",
        "message_search_template": "搜索模板必须包含 {query}。",
        "message_no_bookmark_on_page": "当前页面不支持收藏。",
        "message_no_password_for_page": "当前页面不是普通网站，无法保存密码。",
        "message_reader_unavailable": "只有普通网页才能进入阅读模式。",
        "message_reader_empty": "没有提取到正文内容。",
        "message_import_failed": "导入失败：文件内容无效。",
        "message_export_failed": "导出失败：无法写入文件。",
        "message_open_file_missing": "文件不存在或已被移动。",
        "address_internal_settings": "设置页 :: xh://settings",
        "address_internal_go": "欢迎页 :: xh://go",
        "address_internal_gomoku": "五子棋 :: xh://gomoku",
    },
    "en-US": {
        "field_title": "Title",
        "field_url": "URL",
        "field_group": "Group",
        "field_site": "Site",
        "field_username": "Username",
        "field_password": "Password",
        "field_notes": "Notes",
        "field_visited_at": "Visited At",
        "field_file": "File",
        "field_status": "Status",
        "field_progress": "Progress",
        "field_path": "Saved To",
        "field_search": "Search",
        "field_created_at": "Created At",
        "all_groups": "All Groups",
        "default_group": "Default",
        "action_import": "Import",
        "action_export": "Export",
        "action_retry": "Retry",
        "action_open_file": "Open File",
        "action_restore": "Restore",
        "action_zoom_in": "Zoom In",
        "action_zoom_out": "Zoom Out",
        "action_zoom_reset": "Reset Zoom",
        "action_reader": "Reader Mode",
        "action_reader_exit": "Exit Reader Mode",
        "action_clear_finished": "Clear Finished",
        "menu_view": "View",
        "restore_last_tab": "Restore Recently Closed Tab",
        "recent_tabs": "Recently Closed",
        "no_recent_tabs": "No recently closed tabs",
        "settings_theme": "Theme",
        "settings_zoom": "Default Zoom",
        "settings_reader": "Reader Mode",
        "settings_recent_tabs": "Recently Closed Tabs",
        "settings_restore_last_tab": "Restore Last Closed Tab",
        "settings_toggle_reader": "Toggle Reader Mode for Current Page",
        "settings_open_download_folder": "Open Download Folder",
        "settings_bookmark_groups": "Bookmark Groups",
        "theme_sky": "Sky",
        "theme_paper": "Paper",
        "theme_graphite": "Graphite",
        "status_theme_changed": "Theme updated",
        "status_zoom_changed": "Zoom updated: {percent}%",
        "status_tab_restored": "Restored a recently closed tab",
        "status_passwords_imported": "Imported passwords: {count}",
        "status_passwords_exported": "Exported passwords: {count}",
        "status_reader_ready": "Reader mode enabled",
        "status_reader_closed": "Reader mode closed",
        "reader_title": "Reader Mode",
        "reader_back": "Back to Page",
        "reader_refresh": "Extract Again",
        "reader_empty": "No readable article content was found on this page.",
        "message_invalid_url": "Please enter a URL.",
        "message_password_origin_required": "Site and password are required.",
        "message_search_template": "Search template must include {query}.",
        "message_no_bookmark_on_page": "This page cannot be bookmarked.",
        "message_no_password_for_page": "This page is not a normal website, so passwords cannot be saved.",
        "message_reader_unavailable": "Reader mode is only available for normal web pages.",
        "message_reader_empty": "No readable content was extracted.",
        "message_import_failed": "Import failed: invalid file content.",
        "message_export_failed": "Export failed: could not write the file.",
        "message_open_file_missing": "The file does not exist anymore.",
        "address_internal_settings": "Settings :: xh://settings",
        "address_internal_go": "Welcome :: xh://go",
        "address_internal_gomoku": "Gomoku :: xh://gomoku",
    },
}
for language_code, additions in EXTRA_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(language_code, {}).update(additions)
PRODUCT_TRANSLATIONS = {
    "zh-CN": {
        "menu_privacy": "隐私",
        "menu_tools": "工具",
        "menu_window": "窗口",
        "action_private_tab": "新建隐私标签页",
        "action_set_master_password": "设置主密码",
        "action_change_master_password": "修改主密码",
        "action_find_in_page": "页内查找",
        "action_show_bookmark_bar": "显示书签栏",
        "action_hide_bookmark_bar": "隐藏书签栏",
        "action_command_palette": "命令面板",
        "action_tab_search": "标签搜索",
        "action_restore_session": "恢复上次会话",
        "action_close_find": "关闭查找",
        "action_next": "下一个",
        "action_previous": "上一个",
        "settings_master_password": "主密码",
        "settings_privacy": "隐私模式",
        "settings_session_restore": "会话恢复",
        "settings_command_palette": "命令面板",
        "settings_bookmark_bar": "书签栏",
        "settings_set_master_password": "设置或修改主密码",
        "settings_open_tab_search": "打开标签搜索",
        "settings_open_command_palette": "打开命令面板",
        "settings_toggle_bookmark_bar": "切换书签栏",
        "dialog_master_password": "主密码",
        "dialog_tab_search": "标签搜索",
        "dialog_command_palette": "命令面板",
        "master_password_intro": "首次启动需要设置主密码，后续进入浏览器时需要解锁。",
        "master_password_current": "当前密码",
        "master_password_new": "新密码",
        "master_password_confirm": "确认密码",
        "master_password_unlock": "解锁",
        "master_password_set": "设置密码",
        "master_password_change": "修改密码",
        "master_password_incorrect": "密码不正确。",
        "master_password_mismatch": "两次输入的密码不一致。",
        "master_password_required": "密码不能为空。",
        "status_master_password_set": "主密码已设置",
        "status_master_password_changed": "主密码已更新",
        "status_private_tab_opened": "已打开隐私标签页",
        "status_session_restored": "已恢复上次会话",
        "status_bookmark_bar_shown": "书签栏已显示",
        "status_bookmark_bar_hidden": "书签栏已隐藏",
        "status_find_started": "已打开页内查找",
        "status_find_closed": "已关闭页内查找",
        "status_ui_refreshed": "界面样式已更新",
        "private_badge": "隐私",
        "private_tab_title": "隐私标签页",
        "command_open_url": "打开网址",
        "command_open_settings": "打开设置",
        "command_open_go": "打开欢迎页",
        "command_open_gomoku": "打开五子棋",
        "command_new_tab": "新建标签页",
        "command_private_tab": "新建隐私标签页",
        "command_find_in_page": "页内查找",
        "command_tab_search": "标签搜索",
        "command_restore_session": "恢复上次会话",
        "command_toggle_bookmark_bar": "切换书签栏",
        "command_change_theme": "切换主题",
        "tab_search_workspace": "工作区",
        "message_master_password_changed": "主密码修改成功。",
        "message_session_empty": "没有可恢复的会话。",
        "message_private_tab_hint": "隐私标签页不会写入历史记录和会话恢复。",
        "message_no_find_target": "当前页面不支持页内查找。",
    },
    "en-US": {
        "menu_privacy": "Privacy",
        "menu_tools": "Tools",
        "menu_window": "Window",
        "action_private_tab": "New Private Tab",
        "action_set_master_password": "Set Master Password",
        "action_change_master_password": "Change Master Password",
        "action_find_in_page": "Find In Page",
        "action_show_bookmark_bar": "Show Bookmark Bar",
        "action_hide_bookmark_bar": "Hide Bookmark Bar",
        "action_command_palette": "Command Palette",
        "action_tab_search": "Tab Search",
        "action_restore_session": "Restore Last Session",
        "action_close_find": "Close Find",
        "action_next": "Next",
        "action_previous": "Previous",
        "settings_master_password": "Master Password",
        "settings_privacy": "Private Mode",
        "settings_session_restore": "Session Restore",
        "settings_command_palette": "Command Palette",
        "settings_bookmark_bar": "Bookmark Bar",
        "settings_set_master_password": "Set or change master password",
        "settings_open_tab_search": "Open tab search",
        "settings_open_command_palette": "Open command palette",
        "settings_toggle_bookmark_bar": "Toggle bookmark bar",
        "dialog_master_password": "Master Password",
        "dialog_tab_search": "Tab Search",
        "dialog_command_palette": "Command Palette",
        "master_password_intro": "Set a master password on first run and unlock the browser on later launches.",
        "master_password_current": "Current Password",
        "master_password_new": "New Password",
        "master_password_confirm": "Confirm Password",
        "master_password_unlock": "Unlock",
        "master_password_set": "Set Password",
        "master_password_change": "Change Password",
        "master_password_incorrect": "Incorrect password.",
        "master_password_mismatch": "The passwords do not match.",
        "master_password_required": "Password cannot be empty.",
        "status_master_password_set": "Master password set",
        "status_master_password_changed": "Master password updated",
        "status_private_tab_opened": "Opened a private tab",
        "status_session_restored": "Restored the last session",
        "status_bookmark_bar_shown": "Bookmark bar shown",
        "status_bookmark_bar_hidden": "Bookmark bar hidden",
        "status_find_started": "Find in page opened",
        "status_find_closed": "Find in page closed",
        "status_ui_refreshed": "UI refreshed",
        "private_badge": "Private",
        "private_tab_title": "Private Tab",
        "command_open_url": "Open URL",
        "command_open_settings": "Open Settings",
        "command_open_go": "Open Welcome Page",
        "command_open_gomoku": "Open Gomoku",
        "command_new_tab": "New Tab",
        "command_private_tab": "New Private Tab",
        "command_find_in_page": "Find In Page",
        "command_tab_search": "Tab Search",
        "command_restore_session": "Restore Last Session",
        "command_toggle_bookmark_bar": "Toggle Bookmark Bar",
        "command_change_theme": "Change Theme",
        "tab_search_workspace": "Workspace",
        "message_master_password_changed": "Master password changed successfully.",
        "message_session_empty": "There is no saved session to restore.",
        "message_private_tab_hint": "Private tabs do not write history or session restore data.",
        "message_no_find_target": "This page does not support in-page find.",
    },
}
for language_code, additions in PRODUCT_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(language_code, {}).update(additions)
TRANSLATIONS["en-GB"] = dict(TRANSLATIONS["en-US"])
for language_code in ("fr-FR", "ru-RU"):
    merged = dict(TRANSLATIONS["en-US"])
    merged.update(TRANSLATIONS.get(language_code, {}))
    TRANSLATIONS[language_code] = merged


def current_texts() -> dict[str, str]:
    app = QApplication.instance()
    if app is None:
        return TRANSLATIONS["zh-CN"]
    bundle = app.property("ui_texts")
    return bundle if isinstance(bundle, dict) else TRANSLATIONS["zh-CN"]


def ui_text(key: str, **kwargs: Any) -> str:
    bundle = current_texts()
    text = bundle.get(key, TRANSLATIONS["zh-CN"].get(key, key))
    return text.format(**kwargs) if kwargs else text


def theme_label(theme_key: str) -> str:
    return ui_text(f"theme_{theme_key}") if f"theme_{theme_key}" in current_texts() else THEMES.get(theme_key, {}).get("label", theme_key)


def bookmark_group_name(record: dict[str, Any]) -> str:
    return str(record.get("group") or ui_text("default_group"))


def format_bytes(size: int) -> str:
    value = float(max(size, 0))
    units = ["B", "KB", "MB", "GB", "TB"]
    for unit in units:
        if value < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(value)} {unit}"
            return f"{value:.1f} {unit}"
        value /= 1024
    return "0 B"


def extract_completion_target(text: str) -> str:
    if " :: " in text:
        _, candidate = text.rsplit(" :: ", 1)
        candidate = candidate.strip()
        if candidate.startswith("xh://") or looks_like_url(candidate) or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", candidate):
            return candidate
    return text


if os.name == "nt":
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [
            ("cbData", wintypes.DWORD),
            ("pbData", ctypes.POINTER(ctypes.c_byte)),
        ]

    crypt32.CryptProtectData.argtypes = [
        ctypes.POINTER(DATA_BLOB),
        wintypes.LPCWSTR,
        ctypes.POINTER(DATA_BLOB),
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(DATA_BLOB),
    ]
    crypt32.CryptProtectData.restype = wintypes.BOOL
    crypt32.CryptUnprotectData.argtypes = [
        ctypes.POINTER(DATA_BLOB),
        ctypes.POINTER(wintypes.LPWSTR),
        ctypes.POINTER(DATA_BLOB),
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(DATA_BLOB),
    ]
    crypt32.CryptUnprotectData.restype = wintypes.BOOL
    kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    kernel32.LocalFree.restype = ctypes.c_void_p


def protect_text(text: str) -> str:
    if not text:
        return ""
    if os.name != "nt":
        return base64.b64encode(text.encode("utf-8")).decode("ascii")
    raw = text.encode("utf-8")
    raw_buffer = ctypes.create_string_buffer(raw)
    blob_in = DATA_BLOB(len(raw), ctypes.cast(raw_buffer, ctypes.POINTER(ctypes.c_byte)))
    blob_out = DATA_BLOB()
    if not crypt32.CryptProtectData(ctypes.byref(blob_in), None, None, None, None, 0x01, ctypes.byref(blob_out)):
        raise ctypes.WinError()
    try:
        protected = ctypes.string_at(blob_out.pbData, blob_out.cbData)
        return base64.b64encode(protected).decode("ascii")
    finally:
        kernel32.LocalFree(blob_out.pbData)


def unprotect_text(value: str) -> str:
    if not value:
        return ""
    if os.name != "nt":
        return base64.b64decode(value.encode("ascii")).decode("utf-8")
    protected = base64.b64decode(value.encode("ascii"))
    protected_buffer = ctypes.create_string_buffer(protected)
    blob_in = DATA_BLOB(len(protected), ctypes.cast(protected_buffer, ctypes.POINTER(ctypes.c_byte)))
    blob_out = DATA_BLOB()
    description = wintypes.LPWSTR()
    if not crypt32.CryptUnprotectData(
        ctypes.byref(blob_in),
        ctypes.byref(description),
        None,
        None,
        None,
        0x01,
        ctypes.byref(blob_out),
    ):
        raise ctypes.WinError()
    try:
        raw = ctypes.string_at(blob_out.pbData, blob_out.cbData)
        return raw.decode("utf-8")
    finally:
        if description:
            kernel32.LocalFree(description)
        kernel32.LocalFree(blob_out.pbData)


MASTER_PASSWORD_ITERATIONS = 240000


def build_master_password_blob(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, MASTER_PASSWORD_ITERATIONS)
    payload = {
        "algorithm": "pbkdf2_sha256",
        "iterations": MASTER_PASSWORD_ITERATIONS,
        "salt": base64.b64encode(salt).decode("ascii"),
        "digest": base64.b64encode(digest).decode("ascii"),
    }
    return protect_text(json.dumps(payload, ensure_ascii=False))


def verify_master_password_blob(blob: str, password: str) -> bool:
    if not blob:
        return False
    try:
        payload = json.loads(unprotect_text(blob))
        iterations = int(payload.get("iterations") or MASTER_PASSWORD_ITERATIONS)
        salt = base64.b64decode(str(payload.get("salt") or "").encode("ascii"))
        expected = base64.b64decode(str(payload.get("digest") or "").encode("ascii"))
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return secrets.compare_digest(actual, expected)
    except Exception:
        return False


def app_data_dir() -> Path:
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / APP_DIR_NAME
    return Path.home() / f".{APP_DIR_NAME}"


def ensure_scheme(url_text: str) -> str:
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url_text):
        return url_text
    return f"https://{url_text}"


def looks_like_url(text: str) -> bool:
    if not text or " " in text:
        return False
    if text.startswith(("localhost", "127.", "192.", "10.")):
        return True
    return bool(re.match(r"^[^/\s]+\.[^/\s]+", text))


def normalize_address_input(text: str, settings: dict[str, Any]) -> str:
    text = extract_completion_target(text.strip())
    if not text:
        return settings["homepage"]
    if text.startswith("xh://"):
        return text
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", text):
        return text
    if looks_like_url(text):
        return ensure_scheme(text)
    return settings["search_template"].format(query=quote_plus(text))


def origin_from_url(url: QUrl) -> str:
    if url.scheme() not in {"http", "https"}:
        return ""
    origin = f"{url.scheme()}://{url.host()}"
    port = url.port()
    default_port = 443 if url.scheme() == "https" else 80
    if port > 0 and port != default_port:
        origin += f":{port}"
    return origin


def normalize_settings_data(raw_settings: dict[str, Any]) -> dict[str, Any]:
    data = deepcopy(DEFAULT_SETTINGS)
    data.update(raw_settings)
    data["language"] = str(data.get("language") or "zh-CN")
    data["theme"] = str(data.get("theme") or "sky")
    if data["theme"] not in THEMES:
        data["theme"] = "sky"
    try:
        zoom_value = int(data.get("default_zoom", 100))
    except (TypeError, ValueError):
        zoom_value = 100
    data["default_zoom"] = max(50, min(200, zoom_value))
    recently_closed = data.get("recently_closed_tabs", [])
    if not isinstance(recently_closed, list):
        recently_closed = []
    normalized_tabs: list[dict[str, str]] = []
    for item in recently_closed[:20]:
        if not isinstance(item, dict):
            continue
        url = str(item.get("url") or "").strip()
        if not url:
            continue
        normalized_tabs.append(
            {
                "title": str(item.get("title") or url),
                "url": url,
                "closed_at": str(item.get("closed_at") or ""),
            }
        )
    data["recently_closed_tabs"] = normalized_tabs
    saved_session = data.get("saved_session", [])
    if not isinstance(saved_session, list):
        saved_session = []
    normalized_session: list[dict[str, Any]] = []
    for item in saved_session[:50]:
        if not isinstance(item, dict):
            continue
        url = str(item.get("url") or "").strip()
        if not url:
            continue
        normalized_session.append(
            {
                "url": url,
                "title": str(item.get("title") or url),
                "workspace": str(item.get("workspace") or "Main"),
                "private": bool(item.get("private", False)),
            }
        )
    data["saved_session"] = normalized_session
    try:
        data["saved_session_index"] = int(data.get("saved_session_index", 0))
    except (TypeError, ValueError):
        data["saved_session_index"] = 0
    data["bookmark_bar_visible"] = bool(data.get("bookmark_bar_visible", True))
    data["session_restore_enabled"] = bool(data.get("session_restore_enabled", True))
    data["command_palette_enabled"] = bool(data.get("command_palette_enabled", True))
    data["startup_locked"] = bool(data.get("startup_locked", True))
    data["master_password_blob"] = str(data.get("master_password_blob") or "")
    data["first_run_completed"] = bool(data.get("first_run_completed", False))
    return data


def normalize_bookmark_record(record: dict[str, Any]) -> dict[str, str]:
    url = str(record.get("url") or "").strip()
    title = str(record.get("title") or url).strip() or url
    group = str(record.get("group") or "").strip() or "默认分组"
    return {"title": title, "url": ensure_scheme(url) if url else "", "group": group}


def normalize_download_record(record: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(record)
    normalized["id"] = str(normalized.get("id") or uuid.uuid4().hex)
    normalized["url"] = str(normalized.get("url") or "")
    normalized["file_name"] = str(normalized.get("file_name") or "")
    normalized["path"] = str(normalized.get("path") or "")
    normalized["status"] = str(normalized.get("status") or "requested")
    normalized["created_at"] = str(normalized.get("created_at") or "")
    normalized["received_bytes"] = int(normalized.get("received_bytes") or 0)
    normalized["total_bytes"] = int(normalized.get("total_bytes") or 0)
    normalized["progress_text"] = str(normalized.get("progress_text") or "")
    return normalized


class BrowserStore:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self.profile_root = self.root / "profile"
        self.profile_root.mkdir(parents=True, exist_ok=True)
        self.settings_path = self.root / "settings.json"
        self.bookmarks_path = self.root / "bookmarks.json"
        self.passwords_path = self.root / "passwords.json"
        self.history_path = self.root / "history.json"
        self.downloads_path = self.root / "downloads.json"

    def _load_json(self, path: Path, default: Any) -> Any:
        if not path.exists():
            return deepcopy(default)
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return deepcopy(default)

    def _write_json(self, path: Path, data: Any) -> None:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def load_settings(self) -> dict[str, Any]:
        return normalize_settings_data(self._load_json(self.settings_path, {}))

    def save_settings(self, settings: dict[str, Any]) -> None:
        self._write_json(self.settings_path, normalize_settings_data(settings))

    def load_bookmarks(self) -> list[dict[str, str]]:
        return [normalize_bookmark_record(item) for item in self._load_json(self.bookmarks_path, []) if isinstance(item, dict)]

    def save_bookmarks(self, bookmarks: list[dict[str, str]]) -> None:
        self._write_json(self.bookmarks_path, [normalize_bookmark_record(item) for item in bookmarks])

    def load_passwords(self) -> list[dict[str, str]]:
        return self._load_json(self.passwords_path, [])

    def save_passwords(self, passwords: list[dict[str, str]]) -> None:
        self._write_json(self.passwords_path, passwords)

    def load_history(self) -> list[dict[str, str]]:
        return self._load_json(self.history_path, [])

    def save_history(self, history_records: list[dict[str, str]]) -> None:
        self._write_json(self.history_path, history_records)

    def load_downloads(self) -> list[dict[str, Any]]:
        return [normalize_download_record(item) for item in self._load_json(self.downloads_path, []) if isinstance(item, dict)]

    def save_downloads(self, download_records: list[dict[str, Any]]) -> None:
        self._write_json(self.downloads_path, download_records)


class BrowserPage(QWebEnginePage):
    internal_navigation_requested = Signal(QUrl)

    def acceptNavigationRequest(self, url: QUrl, nav_type: QWebEnginePage.NavigationType, is_main_frame: bool) -> bool:
        if url.scheme() == "xh":
            self.internal_navigation_requested.emit(url)
            return False
        return super().acceptNavigationRequest(url, nav_type, is_main_frame)


class BrowserView(QWebEngineView):
    internal_navigation_requested = Signal(QUrl)

    def __init__(self, profile: QWebEngineProfile, parent: QWidget | None = None):
        super().__init__(parent)
        page = BrowserPage(profile, self)
        page.internal_navigation_requested.connect(self.internal_navigation_requested)
        self.setPage(page)
        self.virtual_url = ""
        self.virtual_title = ""
        self.reader_state: dict[str, Any] | None = None

    def load_external(self, url: QUrl) -> None:
        self.virtual_url = ""
        self.virtual_title = ""
        self.reader_state = None
        self.setUrl(url)

    def load_internal(self, virtual_url: str, title: str, html_text: str) -> None:
        self.virtual_url = virtual_url
        self.virtual_title = title
        self.setHtml(html_text, QUrl(virtual_url))

    def display_title(self) -> str:
        return self.virtual_title or self.title().strip() or ui_text("tab_new")

    def display_url(self) -> str:
        return self.virtual_url or self.url().toString()


class BookmarkEditDialog(QDialog):
    def __init__(self, parent: QWidget | None = None, bookmark: dict[str, str] | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_bookmarks"))
        self.title_input = QLineEdit(bookmark["title"] if bookmark else "")
        self.url_input = QLineEdit(bookmark["url"] if bookmark else "")

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow("标题", self.title_input)
        form.addRow("网址", self.url_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def payload(self) -> dict[str, str]:
        return {
            "title": self.title_input.text().strip() or self.url_input.text().strip(),
            "url": ensure_scheme(self.url_input.text().strip()),
        }

    def accept(self) -> None:
        if not self.url_input.text().strip():
            QMessageBox.warning(self, APP_NAME, "请输入网址。")
            return
        super().accept()


class PasswordEditDialog(QDialog):
    def __init__(self, parent: QWidget | None = None, record: dict[str, str] | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_passwords"))
        self.origin_input = QLineEdit(record["origin"] if record else "")
        self.username_input = QLineEdit(record["username"] if record else "")
        self.password_input = QLineEdit(record["password"] if record else "")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.notes_input = QTextEdit(record["notes"] if record else "")
        self.notes_input.setFixedHeight(88)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow("站点", self.origin_input)
        form.addRow("用户名", self.username_input)
        form.addRow("密码", self.password_input)
        form.addRow("备注", self.notes_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def payload(self) -> dict[str, str]:
        return {
            "origin": self.origin_input.text().strip(),
            "username": self.username_input.text().strip(),
            "password": self.password_input.text(),
            "notes": self.notes_input.toPlainText().strip(),
        }

    def accept(self) -> None:
        payload = self.payload()
        if not payload["origin"] or not payload["password"]:
            QMessageBox.warning(self, APP_NAME, "站点和密码不能为空。")
            return
        super().accept()


class GeneralSettingsDialog(QDialog):
    def __init__(self, settings: dict[str, str], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("menu_settings"))
        self.homepage_input = QLineEdit(settings["homepage"])
        self.search_input = QLineEdit(settings["search_template"])

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow("首页", self.homepage_input)
        form.addRow("搜索模板", self.search_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def payload(self) -> dict[str, str]:
        return {
            "homepage": normalize_address_input(self.homepage_input.text(), DEFAULT_SETTINGS),
            "search_template": self.search_input.text().strip(),
        }

    def accept(self) -> None:
        if "{query}" not in self.search_input.text():
            QMessageBox.warning(self, APP_NAME, "搜索模板必须包含 {query}。")
            return
        super().accept()


class BookmarkManagerDialog(QDialog):
    open_requested = Signal(str)

    def __init__(self, bookmarks: list[dict[str, str]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_bookmarks"))
        self.resize(720, 420)
        self.bookmarks = deepcopy(bookmarks)
        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["标题", "网址"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)

        add_button = QPushButton(ui_text("action_add"))
        edit_button = QPushButton(ui_text("action_edit"))
        delete_button = QPushButton(ui_text("action_delete"))
        open_button = QPushButton(ui_text("action_open"))
        close_button = QPushButton(ui_text("action_done"))

        add_button.clicked.connect(self.add_bookmark)
        edit_button.clicked.connect(self.edit_bookmark)
        delete_button.clicked.connect(self.delete_bookmark)
        open_button.clicked.connect(self.open_bookmark)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        for button in (add_button, edit_button, delete_button, open_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table)
        layout.addLayout(buttons)
        self.refresh()

    def selected_row(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        return rows[0].row() if rows else -1

    def refresh(self) -> None:
        self.table.setRowCount(len(self.bookmarks))
        for row, bookmark in enumerate(self.bookmarks):
            self.table.setItem(row, 0, QTableWidgetItem(bookmark["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(bookmark["url"]))

    def add_bookmark(self) -> None:
        dialog = BookmarkEditDialog(self)
        if dialog.exec():
            self.bookmarks.append(dialog.payload())
            self.refresh()

    def edit_bookmark(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        dialog = BookmarkEditDialog(self, self.bookmarks[row])
        if dialog.exec():
            self.bookmarks[row] = dialog.payload()
            self.refresh()

    def delete_bookmark(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        del self.bookmarks[row]
        self.refresh()

    def open_bookmark(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        self.open_requested.emit(self.bookmarks[row]["url"])


class PasswordManagerDialog(QDialog):
    open_requested = Signal(str)

    def __init__(self, passwords: list[dict[str, str]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_passwords"))
        self.resize(760, 420)
        self.passwords = deepcopy(passwords)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["站点", "用户名", "密码", "备注"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)

        add_button = QPushButton(ui_text("action_add"))
        edit_button = QPushButton(ui_text("action_edit"))
        delete_button = QPushButton(ui_text("action_delete"))
        open_button = QPushButton(ui_text("action_open"))
        close_button = QPushButton(ui_text("action_done"))

        add_button.clicked.connect(self.add_password)
        edit_button.clicked.connect(self.edit_password)
        delete_button.clicked.connect(self.delete_password)
        open_button.clicked.connect(self.open_site)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        for button in (add_button, edit_button, delete_button, open_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table)
        layout.addLayout(buttons)
        self.refresh()

    def selected_row(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        return rows[0].row() if rows else -1

    def refresh(self) -> None:
        self.table.setRowCount(len(self.passwords))
        for row, record in enumerate(self.passwords):
            self.table.setItem(row, 0, QTableWidgetItem(record["origin"]))
            self.table.setItem(row, 1, QTableWidgetItem(record["username"]))
            self.table.setItem(row, 2, QTableWidgetItem("•" * max(4, len(record["password"]))))
            self.table.setItem(row, 3, QTableWidgetItem(record["notes"]))

    def add_password(self) -> None:
        dialog = PasswordEditDialog(self)
        if dialog.exec():
            payload = dialog.payload()
            payload["id"] = uuid.uuid4().hex
            self.passwords.append(payload)
            self.refresh()

    def edit_password(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        dialog = PasswordEditDialog(self, self.passwords[row])
        if dialog.exec():
            updated = dialog.payload()
            updated["id"] = self.passwords[row]["id"]
            self.passwords[row] = updated
            self.refresh()

    def delete_password(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        del self.passwords[row]
        self.refresh()

    def open_site(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        self.open_requested.emit(self.passwords[row]["origin"])


class HistoryManagerDialog(QDialog):
    open_requested = Signal(str)

    def __init__(self, history_records: list[dict[str, str]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_history"))
        self.resize(820, 440)
        self.history_records = deepcopy(history_records)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["标题", "网址", "访问时间"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)

        open_button = QPushButton(ui_text("action_open"))
        delete_button = QPushButton(ui_text("action_delete"))
        clear_button = QPushButton(ui_text("action_clear"))
        close_button = QPushButton(ui_text("action_done"))

        open_button.clicked.connect(self.open_history_item)
        delete_button.clicked.connect(self.delete_history_item)
        clear_button.clicked.connect(self.clear_history)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        for button in (open_button, delete_button, clear_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table)
        layout.addLayout(buttons)
        self.refresh()

    def selected_row(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        return rows[0].row() if rows else -1

    def refresh(self) -> None:
        self.table.setRowCount(len(self.history_records))
        for row, record in enumerate(self.history_records):
            self.table.setItem(row, 0, QTableWidgetItem(record["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(record["url"]))
            self.table.setItem(row, 2, QTableWidgetItem(record["visited_at"]))

    def open_history_item(self) -> None:
        row = self.selected_row()
        if row >= 0:
            self.open_requested.emit(self.history_records[row]["url"])

    def delete_history_item(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        del self.history_records[row]
        self.refresh()

    def clear_history(self) -> None:
        self.history_records.clear()
        self.refresh()


class DownloadsManagerDialog(QDialog):
    open_requested = Signal(str)
    reveal_requested = Signal(str)

    def __init__(self, download_records: list[dict[str, Any]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_downloads"))
        self.resize(920, 460)
        self.download_records = deepcopy(download_records)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["文件", "网址", "状态", "进度", "保存位置"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)

        open_url_button = QPushButton(ui_text("action_open_source"))
        reveal_button = QPushButton(ui_text("action_open_folder"))
        delete_button = QPushButton(ui_text("action_delete"))
        close_button = QPushButton(ui_text("action_done"))

        open_url_button.clicked.connect(self.open_source_url)
        reveal_button.clicked.connect(self.reveal_file)
        delete_button.clicked.connect(self.delete_record)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        for button in (open_url_button, reveal_button, delete_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table)
        layout.addLayout(buttons)
        self.refresh()

    def selected_row(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        return rows[0].row() if rows else -1

    def refresh(self) -> None:
        self.table.setRowCount(len(self.download_records))
        for row, record in enumerate(self.download_records):
            self.table.setItem(row, 0, QTableWidgetItem(record.get("file_name", "")))
            self.table.setItem(row, 1, QTableWidgetItem(record.get("url", "")))
            self.table.setItem(row, 2, QTableWidgetItem(record.get("status", "")))
            self.table.setItem(row, 3, QTableWidgetItem(record.get("progress_text", "")))
            self.table.setItem(row, 4, QTableWidgetItem(record.get("path", "")))

    def open_source_url(self) -> None:
        row = self.selected_row()
        if row >= 0:
            self.open_requested.emit(self.download_records[row].get("url", ""))

    def reveal_file(self) -> None:
        row = self.selected_row()
        if row >= 0:
            self.reveal_requested.emit(self.download_records[row].get("path", ""))

    def delete_record(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        del self.download_records[row]
        self.refresh()


class BookmarkEditDialog(QDialog):
    def __init__(self, parent: QWidget | None = None, bookmark: dict[str, str] | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_bookmarks"))
        self.title_input = QLineEdit(bookmark.get("title", "") if bookmark else "")
        self.url_input = QLineEdit(bookmark.get("url", "") if bookmark else "")
        self.group_input = QLineEdit(bookmark_group_name(bookmark or {}) if bookmark else ui_text("default_group"))

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow(ui_text("field_title"), self.title_input)
        form.addRow(ui_text("field_url"), self.url_input)
        form.addRow(ui_text("field_group"), self.group_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def payload(self) -> dict[str, str]:
        return normalize_bookmark_record(
            {
                "title": self.title_input.text().strip() or self.url_input.text().strip(),
                "url": self.url_input.text().strip(),
                "group": self.group_input.text().strip() or ui_text("default_group"),
            }
        )

    def accept(self) -> None:
        if not self.url_input.text().strip():
            QMessageBox.warning(self, APP_NAME, ui_text("message_invalid_url"))
            return
        super().accept()


class PasswordEditDialog(QDialog):
    def __init__(self, parent: QWidget | None = None, record: dict[str, str] | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_passwords"))
        self.origin_input = QLineEdit(record.get("origin", "") if record else "")
        self.username_input = QLineEdit(record.get("username", "") if record else "")
        self.password_input = QLineEdit(record.get("password", "") if record else "")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.notes_input = QTextEdit(record.get("notes", "") if record else "")
        self.notes_input.setFixedHeight(88)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow(ui_text("field_site"), self.origin_input)
        form.addRow(ui_text("field_username"), self.username_input)
        form.addRow(ui_text("field_password"), self.password_input)
        form.addRow(ui_text("field_notes"), self.notes_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def payload(self) -> dict[str, str]:
        return {
            "origin": self.origin_input.text().strip(),
            "username": self.username_input.text().strip(),
            "password": self.password_input.text(),
            "notes": self.notes_input.toPlainText().strip(),
        }

    def accept(self) -> None:
        payload = self.payload()
        if not payload["origin"] or not payload["password"]:
            QMessageBox.warning(self, APP_NAME, ui_text("message_password_origin_required"))
            return
        super().accept()


class GeneralSettingsDialog(QDialog):
    def __init__(self, settings: dict[str, Any], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("menu_settings"))
        self.homepage_input = QLineEdit(str(settings.get("homepage", DEFAULT_SETTINGS["homepage"])))
        self.search_input = QLineEdit(str(settings.get("search_template", DEFAULT_SETTINGS["search_template"])))

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow(ui_text("settings_homepage"), self.homepage_input)
        form.addRow(ui_text("settings_search"), self.search_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def payload(self) -> dict[str, str]:
        return {
            "homepage": normalize_address_input(self.homepage_input.text(), DEFAULT_SETTINGS),
            "search_template": self.search_input.text().strip(),
        }

    def accept(self) -> None:
        if "{query}" not in self.search_input.text():
            QMessageBox.warning(self, APP_NAME, ui_text("message_search_template"))
            return
        super().accept()


class BookmarkManagerDialog(QDialog):
    open_requested = Signal(str)

    def __init__(self, bookmarks: list[dict[str, str]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_bookmarks"))
        self.resize(820, 460)
        self.bookmarks = [normalize_bookmark_record(item) for item in deepcopy(bookmarks)]
        self.filtered_indices: list[int] = []
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(ui_text("field_search"))
        self.search_input.textChanged.connect(self.refresh)
        self.group_filter = QComboBox()
        self.group_filter.currentIndexChanged.connect(self.refresh)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels([ui_text("field_title"), ui_text("field_url"), ui_text("field_group")])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)

        add_button = QPushButton(ui_text("action_add"))
        edit_button = QPushButton(ui_text("action_edit"))
        delete_button = QPushButton(ui_text("action_delete"))
        open_button = QPushButton(ui_text("action_open"))
        close_button = QPushButton(ui_text("action_done"))

        add_button.clicked.connect(self.add_bookmark)
        edit_button.clicked.connect(self.edit_bookmark)
        delete_button.clicked.connect(self.delete_bookmark)
        open_button.clicked.connect(self.open_bookmark)
        close_button.clicked.connect(self.accept)

        filters = QHBoxLayout()
        filters.addWidget(self.search_input)
        filters.addWidget(self.group_filter)

        buttons = QHBoxLayout()
        for button in (add_button, edit_button, delete_button, open_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addLayout(filters)
        layout.addWidget(self.table)
        layout.addLayout(buttons)
        self._update_group_filter_options()
        self.refresh()

    def _update_group_filter_options(self) -> None:
        current_group = self.group_filter.currentData()
        groups = sorted({bookmark_group_name(bookmark) for bookmark in self.bookmarks})
        self.group_filter.blockSignals(True)
        self.group_filter.clear()
        self.group_filter.addItem(ui_text("all_groups"), "")
        for group in groups:
            self.group_filter.addItem(group, group)
        index = self.group_filter.findData(current_group)
        self.group_filter.setCurrentIndex(index if index >= 0 else 0)
        self.group_filter.blockSignals(False)

    def selected_row(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        return rows[0].row() if rows else -1

    def selected_bookmark_index(self) -> int:
        row = self.selected_row()
        return self.filtered_indices[row] if row >= 0 and row < len(self.filtered_indices) else -1

    def refresh(self) -> None:
        search_text = self.search_input.text().strip().lower()
        selected_group = self.group_filter.currentData()
        self.filtered_indices = []
        for index, bookmark in enumerate(self.bookmarks):
            haystack = " ".join([bookmark.get("title", ""), bookmark.get("url", ""), bookmark_group_name(bookmark)]).lower()
            if search_text and search_text not in haystack:
                continue
            if selected_group and bookmark_group_name(bookmark) != selected_group:
                continue
            self.filtered_indices.append(index)
        self.table.setRowCount(len(self.filtered_indices))
        for row, bookmark_index in enumerate(self.filtered_indices):
            bookmark = self.bookmarks[bookmark_index]
            self.table.setItem(row, 0, QTableWidgetItem(bookmark["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(bookmark["url"]))
            self.table.setItem(row, 2, QTableWidgetItem(bookmark_group_name(bookmark)))

    def add_bookmark(self) -> None:
        dialog = BookmarkEditDialog(self)
        if dialog.exec():
            self.bookmarks.append(dialog.payload())
            self._update_group_filter_options()
            self.refresh()

    def edit_bookmark(self) -> None:
        bookmark_index = self.selected_bookmark_index()
        if bookmark_index < 0:
            return
        dialog = BookmarkEditDialog(self, self.bookmarks[bookmark_index])
        if dialog.exec():
            self.bookmarks[bookmark_index] = dialog.payload()
            self._update_group_filter_options()
            self.refresh()

    def delete_bookmark(self) -> None:
        bookmark_index = self.selected_bookmark_index()
        if bookmark_index < 0:
            return
        del self.bookmarks[bookmark_index]
        self._update_group_filter_options()
        self.refresh()

    def open_bookmark(self) -> None:
        bookmark_index = self.selected_bookmark_index()
        if bookmark_index < 0:
            return
        self.open_requested.emit(self.bookmarks[bookmark_index]["url"])


class PasswordManagerDialog(QDialog):
    open_requested = Signal(str)

    def __init__(self, passwords: list[dict[str, str]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_passwords"))
        self.resize(860, 460)
        self.passwords = deepcopy(passwords)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(
            [ui_text("field_site"), ui_text("field_username"), ui_text("field_password"), ui_text("field_notes")]
        )
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)

        add_button = QPushButton(ui_text("action_add"))
        edit_button = QPushButton(ui_text("action_edit"))
        delete_button = QPushButton(ui_text("action_delete"))
        open_button = QPushButton(ui_text("action_open"))
        import_button = QPushButton(ui_text("action_import"))
        export_button = QPushButton(ui_text("action_export"))
        close_button = QPushButton(ui_text("action_done"))

        add_button.clicked.connect(self.add_password)
        edit_button.clicked.connect(self.edit_password)
        delete_button.clicked.connect(self.delete_password)
        open_button.clicked.connect(self.open_site)
        import_button.clicked.connect(self.import_passwords)
        export_button.clicked.connect(self.export_passwords)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        for button in (add_button, edit_button, delete_button, open_button, import_button, export_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table)
        layout.addLayout(buttons)
        self.refresh()

    def selected_row(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        return rows[0].row() if rows else -1

    def refresh(self) -> None:
        self.table.setRowCount(len(self.passwords))
        for row, record in enumerate(self.passwords):
            self.table.setItem(row, 0, QTableWidgetItem(record["origin"]))
            self.table.setItem(row, 1, QTableWidgetItem(record["username"]))
            self.table.setItem(row, 2, QTableWidgetItem("•" * max(4, len(record["password"]))))
            self.table.setItem(row, 3, QTableWidgetItem(record["notes"]))

    def add_password(self) -> None:
        dialog = PasswordEditDialog(self)
        if dialog.exec():
            payload = dialog.payload()
            payload["id"] = uuid.uuid4().hex
            self.passwords.append(payload)
            self.refresh()

    def edit_password(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        dialog = PasswordEditDialog(self, self.passwords[row])
        if dialog.exec():
            updated = dialog.payload()
            updated["id"] = self.passwords[row].get("id", uuid.uuid4().hex)
            self.passwords[row] = updated
            self.refresh()

    def delete_password(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        del self.passwords[row]
        self.refresh()

    def open_site(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        self.open_requested.emit(self.passwords[row]["origin"])

    def import_passwords(self) -> None:
        path_text, _ = QFileDialog.getOpenFileName(self, ui_text("action_import"), str(Path.home()), "JSON Files (*.json)")
        if not path_text:
            return
        try:
            raw = json.loads(Path(path_text).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            QMessageBox.warning(self, APP_NAME, ui_text("message_import_failed"))
            return
        candidates = raw.get("passwords", []) if isinstance(raw, dict) else raw
        if not isinstance(candidates, list):
            QMessageBox.warning(self, APP_NAME, ui_text("message_import_failed"))
            return
        merged: dict[tuple[str, str], dict[str, str]] = {
            (item.get("origin", ""), item.get("username", "")): dict(item) for item in self.passwords
        }
        imported_count = 0
        for item in candidates:
            if not isinstance(item, dict):
                continue
            origin = str(item.get("origin") or "").strip()
            password = str(item.get("password") or "")
            if not origin or not password:
                continue
            username = str(item.get("username") or "").strip()
            merged[(origin, username)] = {
                "id": str(item.get("id") or uuid.uuid4().hex),
                "origin": origin,
                "username": username,
                "password": password,
                "notes": str(item.get("notes") or "").strip(),
            }
            imported_count += 1
        self.passwords = list(merged.values())
        self.refresh()
        QMessageBox.information(self, APP_NAME, ui_text("status_passwords_imported", count=imported_count))

    def export_passwords(self) -> None:
        target = Path.home() / "xh-passwords.json"
        path_text, _ = QFileDialog.getSaveFileName(self, ui_text("action_export"), str(target), "JSON Files (*.json)")
        if not path_text:
            return
        try:
            Path(path_text).write_text(json.dumps(self.passwords, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            QMessageBox.warning(self, APP_NAME, ui_text("message_export_failed"))
            return
        QMessageBox.information(self, APP_NAME, ui_text("status_passwords_exported", count=len(self.passwords)))


class HistoryManagerDialog(QDialog):
    open_requested = Signal(str)

    def __init__(self, history_records: list[dict[str, str]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_history"))
        self.resize(820, 440)
        self.history_records = deepcopy(history_records)
        self.filtered_indices: list[int] = []
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(ui_text("field_search"))
        self.search_input.textChanged.connect(self.refresh)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels([ui_text("field_title"), ui_text("field_url"), ui_text("field_visited_at")])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)

        open_button = QPushButton(ui_text("action_open"))
        delete_button = QPushButton(ui_text("action_delete"))
        clear_button = QPushButton(ui_text("action_clear"))
        close_button = QPushButton(ui_text("action_done"))

        open_button.clicked.connect(self.open_history_item)
        delete_button.clicked.connect(self.delete_history_item)
        clear_button.clicked.connect(self.clear_history)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        for button in (open_button, delete_button, clear_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.search_input)
        layout.addWidget(self.table)
        layout.addLayout(buttons)
        self.refresh()

    def selected_row(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        return rows[0].row() if rows else -1

    def selected_history_index(self) -> int:
        row = self.selected_row()
        return self.filtered_indices[row] if row >= 0 and row < len(self.filtered_indices) else -1

    def refresh(self) -> None:
        search_text = self.search_input.text().strip().lower()
        self.filtered_indices = []
        for index, record in enumerate(self.history_records):
            haystack = " ".join([record.get("title", ""), record.get("url", ""), record.get("visited_at", "")]).lower()
            if search_text and search_text not in haystack:
                continue
            self.filtered_indices.append(index)
        self.table.setRowCount(len(self.filtered_indices))
        for row, history_index in enumerate(self.filtered_indices):
            record = self.history_records[history_index]
            self.table.setItem(row, 0, QTableWidgetItem(record["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(record["url"]))
            self.table.setItem(row, 2, QTableWidgetItem(record["visited_at"]))

    def open_history_item(self) -> None:
        history_index = self.selected_history_index()
        if history_index >= 0:
            self.open_requested.emit(self.history_records[history_index]["url"])

    def delete_history_item(self) -> None:
        history_index = self.selected_history_index()
        if history_index < 0:
            return
        del self.history_records[history_index]
        self.refresh()

    def clear_history(self) -> None:
        self.history_records.clear()
        self.refresh()


class DownloadsManagerDialog(QDialog):
    open_requested = Signal(str)
    reveal_requested = Signal(str)
    open_file_requested = Signal(str)
    retry_requested = Signal(str)

    def __init__(self, download_records: list[dict[str, Any]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_manage_downloads"))
        self.resize(980, 480)
        self.download_records = [normalize_download_record(item) for item in deepcopy(download_records)]
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            [ui_text("field_file"), ui_text("field_status"), ui_text("field_progress"), ui_text("field_url"), ui_text("field_path")]
        )
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)

        open_url_button = QPushButton(ui_text("action_open_source"))
        open_file_button = QPushButton(ui_text("action_open_file"))
        reveal_button = QPushButton(ui_text("action_open_folder"))
        retry_button = QPushButton(ui_text("action_retry"))
        delete_button = QPushButton(ui_text("action_delete"))
        close_button = QPushButton(ui_text("action_done"))

        open_url_button.clicked.connect(self.open_source_url)
        open_file_button.clicked.connect(self.open_file)
        reveal_button.clicked.connect(self.reveal_file)
        retry_button.clicked.connect(self.retry_download)
        delete_button.clicked.connect(self.delete_record)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        for button in (open_url_button, open_file_button, reveal_button, retry_button, delete_button):
            buttons.addWidget(button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table)
        layout.addLayout(buttons)
        self.refresh()

    def selected_row(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        return rows[0].row() if rows else -1

    def refresh(self) -> None:
        self.table.setRowCount(len(self.download_records))
        for row, record in enumerate(self.download_records):
            self.table.setItem(row, 0, QTableWidgetItem(record.get("file_name", "")))
            self.table.setItem(row, 1, QTableWidgetItem(str(record.get("status", "")).replace("_", " ").title()))
            progress = QProgressBar(self.table)
            progress.setAlignment(Qt.AlignCenter)
            received = int(record.get("received_bytes", 0) or 0)
            total = int(record.get("total_bytes", 0) or 0)
            status = str(record.get("status", ""))
            if total > 0:
                percent = max(0, min(100, int(received * 100 / total)))
                progress.setRange(0, 100)
                progress.setValue(percent)
                progress.setFormat(f"{percent}% ({format_bytes(received)} / {format_bytes(total)})")
            elif status == "in_progress":
                progress.setRange(0, 0)
                progress.setFormat(record.get("progress_text", "") or format_bytes(received))
            else:
                progress.setRange(0, 100)
                progress.setValue(100 if status == "completed" else 0)
                progress.setFormat(record.get("progress_text", "") or status.replace("_", " ").title())
            self.table.setCellWidget(row, 2, progress)
            self.table.setItem(row, 3, QTableWidgetItem(record.get("url", "")))
            self.table.setItem(row, 4, QTableWidgetItem(record.get("path", "")))

    def open_source_url(self) -> None:
        row = self.selected_row()
        if row >= 0:
            self.open_requested.emit(self.download_records[row].get("url", ""))

    def reveal_file(self) -> None:
        row = self.selected_row()
        if row >= 0:
            self.reveal_requested.emit(self.download_records[row].get("path", ""))

    def open_file(self) -> None:
        row = self.selected_row()
        if row >= 0:
            self.open_file_requested.emit(self.download_records[row].get("path", ""))

    def retry_download(self) -> None:
        row = self.selected_row()
        if row >= 0:
            self.retry_requested.emit(self.download_records[row].get("url", ""))

    def delete_record(self) -> None:
        row = self.selected_row()
        if row < 0:
            return
        del self.download_records[row]
        self.refresh()


class BrowserWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.store = BrowserStore(app_data_dir())
        self.settings_data = self.store.load_settings()
        self.bookmarks = self.store.load_bookmarks()
        self.password_records = self._load_password_records()
        self.history_records = self.store.load_history()
        self.download_records = self.store.load_downloads()
        self.active_downloads: dict[int, QWebEngineDownloadRequest] = {}
        self.nav_bar: QToolBar | None = None
        QApplication.instance().setProperty(
            "ui_texts",
            TRANSLATIONS.get(self.settings_data.get("language", "zh-CN"), TRANSLATIONS["zh-CN"]),
        )

        self.profile = QWebEngineProfile(APP_DIR_NAME, self)
        self.profile.setPersistentStoragePath(str(self.store.profile_root / "storage"))
        self.profile.setCachePath(str(self.store.profile_root / "cache"))
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.ForcePersistentCookies)
        self.profile.setHttpCacheType(QWebEngineProfile.DiskHttpCache)
        self.profile.downloadRequested.connect(self.handle_download_requested)
        profile_settings = self.profile.settings()
        profile_settings.setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
        profile_settings.setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        profile_settings.setAttribute(QWebEngineSettings.FullScreenSupportEnabled, True)

        self.setWindowTitle(APP_NAME)
        self.resize(1380, 920)
        self.setWindowIcon(QIcon())
        self.setStatusBar(QStatusBar(self))

        self.address_bar = QLineEdit()
        self.address_bar.returnPressed.connect(self.load_address_from_bar)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setDocumentMode(True)
        self.tabs.setMovable(True)
        self.tabs.currentChanged.connect(self.on_current_tab_changed)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.setCentralWidget(self.tabs)

        self._build_app_menu()
        self._build_nav_toolbar()
        self._apply_theme()
        start_url = QUrl("xh://go") if not self.settings_data.get("first_run_completed", False) else QUrl(self.settings_data["homepage"])
        self.add_tab(start_url)
        if not self.settings_data.get("first_run_completed", False):
            self.settings_data["first_run_completed"] = True
            self.store.save_settings(self.settings_data)

    def _build_menu(self) -> None:
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("文件")
        file_menu.addAction("新建标签页", self.new_tab)
        file_menu.addAction("关闭标签页", self.close_current_tab)
        file_menu.addSeparator()
        file_menu.addAction("退出", self.close)

        navigate_menu = menu_bar.addMenu("浏览")
        navigate_menu.addAction("后退", self.go_back)
        navigate_menu.addAction("前进", self.go_forward)
        navigate_menu.addAction("刷新", self.reload_page)
        navigate_menu.addAction("首页", self.go_home)

        self.bookmarks_menu = menu_bar.addMenu("收藏")
        self.bookmarks_menu.aboutToShow.connect(self.populate_bookmarks_menu)

        passwords_menu = menu_bar.addMenu("密码")
        passwords_menu.addAction("保存当前站点密码", self.save_current_site_password)
        passwords_menu.addAction("管理密码", self.manage_passwords)

        settings_menu = menu_bar.addMenu("设置")
        settings_menu.addAction("打开 xh://settings", self.open_settings_page)
        settings_menu.addAction("编辑基础设置", self.open_general_settings)

    def _build_toolbar(self) -> None:
        nav_bar = QToolBar("导航", self)
        nav_bar.setMovable(False)
        self.addToolBar(nav_bar)

        actions = [
            ("后退", self.go_back),
            ("前进", self.go_forward),
            ("刷新", self.reload_page),
            ("首页", self.go_home),
            ("新标签", self.new_tab),
            ("加收藏", self.add_current_bookmark),
            ("设置", self.open_settings_page),
        ]
        for text, handler in actions:
            action = QAction(text, self)
            action.triggered.connect(handler)
            nav_bar.addAction(action)
        nav_bar.addWidget(self.address_bar)

    def change_language(self, language_code: str) -> None:
        if language_code not in dict(LANGUAGE_OPTIONS):
            return
        self.settings_data["language"] = language_code
        self.store.save_settings(self.settings_data)
        QApplication.instance().setProperty(
            "ui_texts",
            TRANSLATIONS.get(language_code, TRANSLATIONS["zh-CN"]),
        )
        self.menuBar().clear()
        if self.nav_bar is not None:
            self.removeToolBar(self.nav_bar)
            self.nav_bar.deleteLater()
            self.nav_bar = None
        self._build_app_menu()
        self._build_nav_toolbar()
        self.setWindowTitle(APP_NAME)
        self.refresh_current_internal_page()

    def refresh_current_internal_page(self) -> None:
        view = self.current_view()
        if not view:
            return
        current_url = view.display_url()
        if current_url.startswith("xh://"):
            self.handle_internal_request(view, QUrl(current_url))

    def _build_app_menu(self) -> None:
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu(ui_text("menu_file"))
        file_menu.addAction(ui_text("new_tab"), self.new_tab)
        file_menu.addAction(ui_text("close_tab"), self.close_current_tab)
        file_menu.addSeparator()
        file_menu.addAction(ui_text("exit"), self.close)

        navigate_menu = menu_bar.addMenu(ui_text("menu_navigate"))
        navigate_menu.addAction(ui_text("back"), self.go_back)
        navigate_menu.addAction(ui_text("forward"), self.go_forward)
        navigate_menu.addAction(ui_text("refresh"), self.reload_page)
        navigate_menu.addAction(ui_text("home"), self.go_home)

        history_menu = menu_bar.addMenu(ui_text("menu_history"))
        history_menu.addAction(ui_text("open_history"), self.manage_history)
        history_menu.addAction(ui_text("clear_history"), self.clear_history)

        self.bookmarks_menu = menu_bar.addMenu(ui_text("menu_bookmarks"))
        self.bookmarks_menu.aboutToShow.connect(self.populate_bookmarks_menu)

        downloads_menu = menu_bar.addMenu(ui_text("menu_downloads"))
        downloads_menu.addAction(ui_text("open_downloads"), self.manage_downloads)
        downloads_menu.addAction(ui_text("open_download_folder"), self.open_download_folder)

        passwords_menu = menu_bar.addMenu(ui_text("menu_passwords"))
        passwords_menu.addAction(ui_text("save_current_password"), self.save_current_site_password)
        passwords_menu.addAction(ui_text("manage_passwords"), self.manage_passwords)

        settings_menu = menu_bar.addMenu(ui_text("menu_settings"))
        settings_menu.addAction(ui_text("open_settings"), self.open_settings_page)
        settings_menu.addAction(ui_text("edit_basics"), self.open_general_settings)
        language_menu = settings_menu.addMenu(ui_text("settings_language"))
        for code, label in LANGUAGE_OPTIONS:
            language_menu.addAction(label, lambda checked=False, language_code=code: self.change_language(language_code))

    def _build_nav_toolbar(self) -> None:
        nav_bar = QToolBar(ui_text("navigation"), self)
        nav_bar.setMovable(False)
        self.addToolBar(nav_bar)
        self.nav_bar = nav_bar

        actions = [
            (ui_text("back"), self.go_back),
            (ui_text("forward"), self.go_forward),
            (ui_text("refresh"), self.reload_page),
            (ui_text("home"), self.go_home),
            (ui_text("new_tab"), self.new_tab),
            (ui_text("bookmark"), self.add_current_bookmark),
            (ui_text("settings"), self.open_settings_page),
        ]
        for text, handler in actions:
            action = QAction(text, self)
            action.triggered.connect(handler)
            nav_bar.addAction(action)
        self.address_bar.setPlaceholderText(ui_text("address_placeholder"))
        nav_bar.addWidget(self.address_bar)

    def _apply_theme(self) -> None:
        self.setStyleSheet(
            f"""
            QMainWindow, QDialog {{
                background: #eef7ff;
            }}
            QMenuBar {{
                background: {LIGHT_BLUE};
                color: #17344e;
            }}
            QMenuBar::item:selected, QMenu::item:selected {{
                background: #c4e4ff;
            }}
            QToolBar {{
                background: {LIGHT_BLUE};
                border-bottom: 1px solid #a6d3fb;
                spacing: 6px;
                padding: 6px;
            }}
            QLineEdit, QTextEdit, QTableWidget {{
                background: white;
                border: 1px solid #9bc9f0;
                border-radius: 6px;
                padding: 6px;
            }}
            QPushButton {{
                background: {LIGHT_BLUE_DARK};
                border: 0;
                border-radius: 6px;
                color: #0b2a43;
                padding: 7px 12px;
            }}
            QPushButton:hover {{
                background: #9fd1fb;
            }}
            QTabBar::tab {{
                background: #d8eeff;
                border: 1px solid #a2cff6;
                padding: 8px 14px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }}
            QTabBar::tab:selected {{
                background: white;
            }}
            """
        )

    def _load_password_records(self) -> list[dict[str, str]]:
        decrypted: list[dict[str, str]] = []
        for record in self.store.load_passwords():
            try:
                decrypted.append(
                    {
                        "id": record["id"],
                        "origin": record["origin"],
                        "username": record.get("username", ""),
                        "password": unprotect_text(record.get("password", "")),
                        "notes": record.get("notes", ""),
                    }
                )
            except Exception:
                continue
        return decrypted

    def _save_password_records(self) -> None:
        encrypted = []
        for record in self.password_records:
            encrypted.append(
                {
                    "id": record["id"],
                    "origin": record["origin"],
                    "username": record.get("username", ""),
                    "password": protect_text(record.get("password", "")),
                    "notes": record.get("notes", ""),
                }
            )
        self.store.save_passwords(encrypted)

    def add_tab(self, url: QUrl | None = None) -> BrowserView:
        view = BrowserView(self.profile, self)
        index = self.tabs.addTab(view, ui_text("tab_new"))
        self.tabs.setCurrentIndex(index)

        view.urlChanged.connect(lambda qurl, current=view: self.on_url_changed(current, qurl))
        view.titleChanged.connect(lambda _title, current=view: self.update_tab(current))
        view.loadFinished.connect(lambda ok, current=view: self.on_load_finished(current, ok))
        view.iconChanged.connect(lambda _icon, current=view: self.update_tab(current))
        view.internal_navigation_requested.connect(lambda internal, current=view: self.handle_internal_request(current, internal))

        target = url or QUrl(self.settings_data["homepage"])
        if target.scheme() == "xh":
            self.handle_internal_request(view, target)
        else:
            view.load_external(target)
        return view

    def current_view(self) -> BrowserView | None:
        widget = self.tabs.currentWidget()
        return widget if isinstance(widget, BrowserView) else None

    def new_tab(self) -> None:
        self.add_tab(QUrl(self.settings_data["homepage"]))

    def close_tab(self, index: int) -> None:
        if self.tabs.count() == 1:
            self.close()
            return
        widget = self.tabs.widget(index)
        self.tabs.removeTab(index)
        if widget:
            widget.deleteLater()

    def close_current_tab(self) -> None:
        self.close_tab(self.tabs.currentIndex())

    def on_current_tab_changed(self, _index: int) -> None:
        current = self.current_view()
        if current:
            self.address_bar.setText(current.display_url())
            self.update_tab(current)

    def update_tab(self, view: BrowserView) -> None:
        index = self.tabs.indexOf(view)
        if index < 0:
            return
        self.tabs.setTabText(index, view.display_title()[:24] or ui_text("tab_new"))
        icon = view.icon()
        if not icon.isNull():
            self.tabs.setTabIcon(index, icon)
        if view is self.current_view():
            self.address_bar.setText(view.display_url())

    def on_url_changed(self, view: BrowserView, qurl: QUrl) -> None:
        if view.virtual_url and qurl.scheme() in {"http", "https"}:
            view.virtual_url = ""
            view.virtual_title = ""
        self.update_tab(view)

    def on_load_finished(self, view: BrowserView, ok: bool) -> None:
        self.update_tab(view)
        if ok:
            self.record_history(view)
            self.statusBar().showMessage(ui_text("status_load_complete"), 2000)
            self.autofill_for_view(view)
        else:
            if not view.display_url().startswith("xh://"):
                self.show_error_page(view)
                return
            self.statusBar().showMessage(ui_text("status_load_failed"), 3000)

    def load_address_from_bar(self) -> None:
        current = self.current_view()
        if current:
            self.load_address(self.address_bar.text(), current)

    def load_address(self, raw_text: str, view: BrowserView | None = None) -> None:
        target = view or self.current_view()
        if not target:
            return
        normalized = normalize_address_input(raw_text, self.settings_data)
        if normalized.startswith("xh://"):
            self.handle_internal_request(target, QUrl(normalized))
            return
        target.load_external(QUrl(normalized))

    def go_back(self) -> None:
        if view := self.current_view():
            view.back()

    def go_forward(self) -> None:
        if view := self.current_view():
            view.forward()

    def reload_page(self) -> None:
        if view := self.current_view():
            view.reload()

    def go_home(self) -> None:
        if view := self.current_view():
            view.load_external(QUrl(self.settings_data["homepage"]))

    def open_settings_page(self) -> None:
        if view := self.current_view():
            self.handle_internal_request(view, QUrl("xh://settings"))

    def build_settings_html(self) -> str:
        language_links = " ".join(
            f"<a class='button' href='xh://settings?action=language&lang={code}'>{html.escape(label)}</a>"
            for code, label in LANGUAGE_OPTIONS
        )
        bookmarks_preview = "".join(
            f"<li><a href='{html.escape(item['url'], quote=True)}'>{html.escape(item['title'])}</a></li>"
            for item in self.bookmarks[:8]
        ) or f"<li>{ui_text('bookmarks_empty')}</li>"
        passwords_preview = "".join(
            f"<li>{html.escape(item['origin'])} / {html.escape(item['username'] or '未填写用户名')}</li>"
            for item in self.password_records[:8]
        ) or f"<li>{ui_text('passwords_empty')}</li>"
        history_preview = "".join(
            f"<li><a href='{html.escape(item['url'], quote=True)}'>{html.escape(item['title'])}</a></li>"
            for item in self.history_records[:8]
        ) or f"<li>{ui_text('history_empty')}</li>"
        downloads_preview = "".join(
            f"<li>{html.escape(item.get('file_name', 'download'))} / {html.escape(item.get('status', ''))}</li>"
            for item in self.download_records[:8]
        ) or f"<li>{ui_text('downloads_empty')}</li>"
        homepage = html.escape(self.settings_data["homepage"])
        search_template = html.escape(self.settings_data["search_template"])
        return f"""
        <!doctype html>
        <html lang="zh-CN">
        <head>
          <meta charset="utf-8">
          <title>{APP_NAME} 设置</title>
          <style>
            body {{
              margin: 0;
              font-family: "Segoe UI", "Microsoft YaHei UI", sans-serif;
              background: radial-gradient(circle at top left, rgba(126,188,243,0.38), transparent 30%), linear-gradient(180deg, #f5fbff 0%, #dbefff 100%);
              color: #16324d;
            }}
            .wrap {{ max-width: 980px; margin: 0 auto; padding: 42px 24px 64px; }}
            h1 {{ font-size: 48px; margin: 0 0 10px; }}
            .sub {{ color: #38607e; margin-bottom: 26px; line-height: 1.6; }}
            .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; }}
            .card {{ background: rgba(255,255,255,0.78); border: 1px solid rgba(126,188,243,0.35); border-radius: 18px; padding: 18px; box-shadow: 0 18px 34px rgba(34, 98, 158, 0.11); }}
            .label {{ font-size: 12px; text-transform: uppercase; letter-spacing: .12em; color: #5587b3; margin-bottom: 10px; }}
            .value {{ font-size: 16px; font-weight: 600; word-break: break-word; }}
            .actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin: 22px 0 30px; }}
            .button {{ display: inline-block; text-decoration: none; background: #8bc3f8; color: #0e2e4a; padding: 11px 16px; border-radius: 12px; font-weight: 700; }}
            ul {{ margin: 10px 0 0; padding-left: 18px; line-height: 1.7; }}
            a {{ color: #0f57a0; }}
          </style>
        </head>
        <body>
          <div class="wrap">
            <h1>{APP_NAME}</h1>
            <div class="sub">{ui_text('settings_intro')}</div>
            <div class="actions">
              <a class="button" href="xh://settings?action=general">{ui_text('settings_edit_general')}</a>
              <a class="button" href="xh://settings?action=history">{ui_text('settings_manage_history')}</a>
              <a class="button" href="xh://settings?action=downloads">{ui_text('settings_manage_downloads')}</a>
              <a class="button" href="xh://settings?action=bookmarks">{ui_text('settings_manage_bookmarks')}</a>
              <a class="button" href="xh://settings?action=passwords">{ui_text('settings_manage_passwords')}</a>
              <a class="button" href="{homepage}">{ui_text('settings_open_home')}</a>
              <a class="button" href="xh://gomoku">{ui_text('gomoku_title')}</a>
            </div>
            <div class="grid">
              <div class="card"><div class="label">{ui_text('settings_language')}</div><div class="value">{html.escape(dict(LANGUAGE_OPTIONS).get(self.settings_data.get('language', 'zh-CN'), '简体中文'))}</div><div class="actions">{language_links}</div></div>
              <div class="card"><div class="label">{ui_text('settings_homepage')}</div><div class="value">{homepage}</div></div>
              <div class="card"><div class="label">{ui_text('settings_search')}</div><div class="value">{search_template}</div></div>
              <div class="card"><div class="label">{ui_text('settings_bookmarks')}</div><div class="value">{len(self.bookmarks)}</div><ul>{bookmarks_preview}</ul></div>
              <div class="card"><div class="label">{ui_text('settings_passwords')}</div><div class="value">{len(self.password_records)}</div><ul>{passwords_preview}</ul></div>
              <div class="card"><div class="label">{ui_text('settings_history')}</div><div class="value">{len(self.history_records)}</div><ul>{history_preview}</ul></div>
              <div class="card"><div class="label">{ui_text('settings_downloads')}</div><div class="value">{len(self.download_records)}</div><ul>{downloads_preview}</ul></div>
            </div>
          </div>
        </body>
        </html>
        """

    def build_go_html(self) -> str:
        releases = [
            ("0.1.0", "最小网页浏览、标签页、浅蓝主题"),
            ("0.2.0", "收藏、密码库、xh://settings"),
            ("0.3.0", "下载管理、历史记录、可打包运行"),
            ("0.4.0", "语言选择、xh://go、xh://gomoku、离线错误页"),
        ]
        release_items = "".join(
            f"<li><strong>{version}</strong> · {html.escape(note)}</li>" for version, note in releases
        )
        return f"""
        <!doctype html>
        <html lang="zh-CN">
        <head>
          <meta charset="utf-8">
          <title>{APP_NAME}</title>
          <style>
            body {{
              margin: 0;
              font-family: "Segoe UI", "Microsoft YaHei UI", sans-serif;
              background: linear-gradient(180deg, #f5fbff 0%, #dbefff 60%, #cfe6ff 100%);
              color: #17324a;
            }}
            .wrap {{ max-width: 1040px; margin: 0 auto; padding: 48px 24px 64px; }}
            h1 {{ font-size: 54px; margin: 0 0 12px; }}
            .sub {{ font-size: 19px; line-height: 1.7; color: #38607e; max-width: 780px; }}
            .grid {{ display: grid; grid-template-columns: 1.3fr 1fr; gap: 18px; margin-top: 28px; }}
            .card {{ background: rgba(255,255,255,0.82); border: 1px solid rgba(126,188,243,0.35); border-radius: 20px; padding: 20px; box-shadow: 0 18px 34px rgba(34, 98, 158, 0.11); }}
            .label {{ font-size: 12px; text-transform: uppercase; letter-spacing: .12em; color: #5587b3; margin-bottom: 10px; }}
            .actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 22px; }}
            .button {{ display: inline-block; text-decoration: none; background: #8bc3f8; color: #0e2e4a; padding: 11px 16px; border-radius: 12px; font-weight: 700; }}
            ul {{ margin: 0; padding-left: 20px; line-height: 1.8; }}
          </style>
        </head>
        <body>
          <div class="wrap">
            <h1>{ui_text('go_title')}</h1>
            <div class="sub">{ui_text('go_subtitle')}</div>
            <div class="actions">
              <a class="button" href="xh://settings">{ui_text('settings')}</a>
              <a class="button" href="xh://gomoku">{ui_text('gomoku_title')}</a>
              <a class="button" href="{html.escape(self.settings_data['homepage'])}">{ui_text('home')}</a>
            </div>
            <div class="grid">
              <div class="card">
                <div class="label">XH-CODEX</div>
                <div>{ui_text('go_features')}</div>
              </div>
              <div class="card">
                <div class="label">{ui_text('go_release_title')}</div>
                <ul>{release_items}</ul>
                <div style="margin-top:12px;"><strong>Current:</strong> {APP_VERSION}</div>
              </div>
            </div>
          </div>
        </body>
        </html>
        """

    def handle_internal_request(self, view: BrowserView, url: QUrl) -> None:
        host = url.host()
        query = parse_qs(urlsplit(url.toString()).query)
        if host == "settings":
            action = query.get("action", [""])[0]
            if action == "language":
                language_code = query.get("lang", [""])[0]
                if language_code:
                    self.change_language(language_code)
            elif action == "theme":
                theme_code = query.get("value", [""])[0]
                if theme_code:
                    self.change_theme(theme_code)
            elif action == "general":
                self.open_general_settings()
            elif action == "history":
                self.manage_history()
            elif action == "downloads":
                self.manage_downloads()
            elif action == "bookmarks":
                self.manage_bookmarks()
            elif action == "passwords":
                self.manage_passwords()
            elif action == "restore_tab":
                try:
                    index = int(query.get("index", ["0"])[0] or 0)
                except ValueError:
                    index = 0
                self.restore_last_closed_tab(index)
            elif action == "zoom_in":
                self.change_zoom(10)
            elif action == "zoom_out":
                self.change_zoom(-10)
            elif action == "zoom_reset":
                self.reset_zoom()
            elif action == "zoom_set":
                try:
                    self.set_default_zoom(int(query.get("value", ["100"])[0]))
                except ValueError:
                    pass
            elif action == "reader_toggle":
                self.toggle_reader_mode()
            elif action == "open_download_folder":
                self.open_download_folder()
            view.load_internal("xh://settings", ui_text("settings"), self.build_settings_html())
            self.update_tab(view)
            return
        if host == "reader":
            if query.get("action", [""])[0] == "exit":
                source_url = (view.reader_state or {}).get("source_url", "")
                if source_url:
                    view.load_external(QUrl(source_url))
                    self.statusBar().showMessage(ui_text("status_reader_closed"), 2000)
                return
            if view.reader_state:
                view.load_internal(view.display_url() or "xh://reader", ui_text("reader_title"), self.build_reader_html(view.reader_state))
                self.update_tab(view)
                return
        super().handle_internal_request(view, url)

    def open_general_settings(self) -> None:
        dialog = GeneralSettingsDialog(self.settings_data, self)
        if dialog.exec():
            self.settings_data.update(dialog.payload())
            self.store.save_settings(self.settings_data)
            self.statusBar().showMessage(ui_text("status_settings_saved"), 2500)
            self.update_address_suggestions()
            self.refresh_current_internal_page()

    def add_current_bookmark(self) -> None:
        view = self.current_view()
        if not view:
            return
        url = view.url().toString()
        if not url or url.startswith("xh://"):
            QMessageBox.information(self, APP_NAME, ui_text("message_no_bookmark_on_page"))
            return
        dialog = BookmarkEditDialog(self, {"title": view.title() or url, "url": url, "group": ui_text("default_group")})
        if dialog.exec():
            self.bookmarks.append(dialog.payload())
            self.store.save_bookmarks(self.bookmarks)
            self.statusBar().showMessage(ui_text("status_bookmark_added"), 2000)
            self.update_address_suggestions()
            self.refresh_current_internal_page()

    def populate_bookmarks_menu(self) -> None:
        self.bookmarks_menu.clear()
        self.bookmarks_menu.addAction(ui_text("bookmark"), self.add_current_bookmark)
        self.bookmarks_menu.addAction(ui_text("dialog_manage_bookmarks"), self.manage_bookmarks)
        self.bookmarks_menu.addSeparator()
        if not self.bookmarks:
            action = QAction(ui_text("bookmarks_empty"), self)
            action.setEnabled(False)
            self.bookmarks_menu.addAction(action)
            return
        groups: dict[str, list[dict[str, str]]] = {}
        for bookmark in self.bookmarks:
            groups.setdefault(bookmark_group_name(bookmark), []).append(bookmark)
        for group_name, items in sorted(groups.items()):
            group_menu = self.bookmarks_menu.addMenu(group_name)
            for bookmark in items[:20]:
                group_menu.addAction(bookmark["title"], lambda checked=False, address=bookmark["url"]: self.load_address(address))

    def manage_bookmarks(self) -> None:
        dialog = BookmarkManagerDialog(self.bookmarks, self)
        dialog.open_requested.connect(lambda address: self.load_address(address))
        if dialog.exec():
            self.bookmarks = [normalize_bookmark_record(item) for item in dialog.bookmarks]
            self.store.save_bookmarks(self.bookmarks)
            self.statusBar().showMessage(ui_text("status_bookmarks_updated"), 2000)
            self.update_address_suggestions()
            self.refresh_current_internal_page()

    def save_current_site_password(self) -> None:
        view = self.current_view()
        if not view:
            return
        origin = origin_from_url(view.url())
        if not origin:
            QMessageBox.information(self, APP_NAME, ui_text("message_no_password_for_page"))
            return
        username, ok = QInputDialog.getText(self, ui_text("field_username"), ui_text("field_username"))
        if not ok:
            return
        password, ok = QInputDialog.getText(self, ui_text("field_password"), ui_text("field_password"), QLineEdit.Password)
        if not ok or not password:
            return
        record = {
            "id": uuid.uuid4().hex,
            "origin": origin,
            "username": username.strip(),
            "password": password,
            "notes": "",
        }
        self.password_records = [item for item in self.password_records if item["origin"] != origin] + [record]
        self._save_password_records()
        self.statusBar().showMessage(ui_text("status_password_saved"), 2000)
        self.refresh_current_internal_page()

    def manage_passwords(self) -> None:
        dialog = PasswordManagerDialog(self.password_records, self)
        dialog.open_requested.connect(lambda address: self.load_address(address))
        if dialog.exec():
            self.password_records = dialog.passwords
            self._save_password_records()
            self.statusBar().showMessage(ui_text("status_passwords_updated"), 2000)
            self.refresh_current_internal_page()

    def manage_history(self) -> None:
        dialog = HistoryManagerDialog(self.history_records, self)
        dialog.open_requested.connect(lambda address: self.load_address(address))
        if dialog.exec():
            self.history_records = dialog.history_records
            self.store.save_history(self.history_records)
            self.update_address_suggestions()
            self.refresh_current_internal_page()

    def clear_history(self) -> None:
        self.history_records = []
        self.store.save_history(self.history_records)
        self.statusBar().showMessage(ui_text("status_history_cleared"), 2000)
        self.update_address_suggestions()
        self.refresh_current_internal_page()

    def manage_downloads(self) -> None:
        dialog = DownloadsManagerDialog(self.download_records, self)
        dialog.open_requested.connect(lambda address: self.load_address(address))
        dialog.reveal_requested.connect(self.reveal_download_path)
        dialog.open_file_requested.connect(self.open_download_file)
        dialog.retry_requested.connect(self.retry_download)
        if dialog.exec():
            self.download_records = [normalize_download_record(item) for item in dialog.download_records]
            self.store.save_downloads(self.download_records)
            self.update_address_suggestions()
            self.refresh_current_internal_page()

    def open_download_file(self, path_text: str) -> None:
        if not path_text:
            return
        path = Path(path_text)
        if not path.exists():
            QMessageBox.warning(self, APP_NAME, ui_text("message_open_file_missing"))
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def retry_download(self, url_text: str) -> None:
        if not url_text:
            return
        self.add_tab(QUrl(url_text))

    def record_history(self, view: BrowserView) -> None:
        super().record_history(view)
        self.update_address_suggestions()

    def handle_download_requested(self, request: QWebEngineDownloadRequest) -> None:
        download_dir = self.default_download_directory()
        download_dir.mkdir(parents=True, exist_ok=True)
        file_name = request.downloadFileName() or request.suggestedFileName() or f"download-{request.id()}"
        request.setDownloadDirectory(str(download_dir))
        request.setDownloadFileName(file_name)

        record = normalize_download_record(
            {
                "id": str(request.id()),
                "url": request.url().toString(),
                "file_name": file_name,
                "path": str(download_dir / file_name),
                "status": "requested",
                "received_bytes": 0,
                "total_bytes": 0,
                "progress_text": "0%",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )
        self._upsert_download_record(record)
        self.active_downloads[request.id()] = request

        request.receivedBytesChanged.connect(lambda req=request: self.update_download_progress(req))
        request.totalBytesChanged.connect(lambda req=request: self.update_download_progress(req))
        request.stateChanged.connect(lambda _state, req=request: self.update_download_state(req))
        request.isFinishedChanged.connect(lambda req=request: self.finish_download(req))
        request.accept()
        self.statusBar().showMessage(ui_text("status_download_started", name=file_name), 3000)
        self.update_address_suggestions()

    def update_download_progress(self, request: QWebEngineDownloadRequest) -> None:
        record = self._find_download_record(str(request.id()))
        if not record:
            return
        received = int(request.receivedBytes())
        total = int(request.totalBytes())
        if total > 0:
            percent = int((received / total) * 100)
            progress_text = f"{percent}% · {format_bytes(received)} / {format_bytes(total)}"
        else:
            progress_text = format_bytes(received)
        record["received_bytes"] = received
        record["total_bytes"] = total
        record["progress_text"] = progress_text
        self.store.save_downloads(self.download_records)

    def finish_download(self, request: QWebEngineDownloadRequest) -> None:
        super().finish_download(request)
        self.update_address_suggestions()

    def build_gomoku_html(self) -> str:
        return f"""
        <!doctype html>
        <html lang="zh-CN">
        <head>
          <meta charset="utf-8">
          <title>{ui_text('gomoku_title')}</title>
          <style>
            body {{
              margin: 0;
              font-family: "Segoe UI", "Microsoft YaHei UI", sans-serif;
              background: linear-gradient(180deg, #edf7ff 0%, #d5ebff 100%);
              color: #16324d;
            }}
            .wrap {{ max-width: 980px; margin: 0 auto; padding: 28px 20px 48px; }}
            .top {{ display: flex; justify-content: space-between; gap: 16px; align-items: center; flex-wrap: wrap; }}
            .actions {{ display: flex; gap: 10px; flex-wrap: wrap; }}
            .button {{ display: inline-block; text-decoration: none; background: #8bc3f8; color: #0e2e4a; padding: 11px 16px; border-radius: 12px; font-weight: 700; cursor: pointer; border: 0; }}
            .board-wrap {{ margin-top: 24px; background: rgba(255,255,255,0.8); border: 1px solid rgba(126,188,243,0.35); border-radius: 20px; padding: 18px; box-shadow: 0 18px 34px rgba(34, 98, 158, 0.11); }}
            canvas {{ width: min(88vw, 720px); height: min(88vw, 720px); max-width: 720px; max-height: 720px; background: #f1d7a2; border-radius: 18px; display: block; margin: 0 auto; box-shadow: inset 0 0 0 1px rgba(0,0,0,0.1); }}
            #status {{ margin-top: 14px; text-align: center; font-size: 18px; font-weight: 700; }}
          </style>
        </head>
        <body>
          <div class="wrap">
            <div class="top">
              <div>
                <h1>{ui_text('gomoku_title')}</h1>
                <div>{ui_text('gomoku_subtitle')}</div>
              </div>
              <div class="actions">
                <button class="button" onclick="resetGame()">{ui_text('gomoku_restart')}</button>
                <a class="button" href="xh://go">{ui_text('gomoku_back')}</a>
              </div>
            </div>
            <div class="board-wrap">
              <canvas id="board" width="720" height="720"></canvas>
              <div id="status"></div>
            </div>
          </div>
          <script>
            const size = 15;
            const board = Array.from({{length: size}}, () => Array(size).fill(0));
            const canvas = document.getElementById('board');
            const ctx = canvas.getContext('2d');
            const gap = 48;
            let current = 1;
            let winner = 0;

            function statusText() {{
              if (winner === 1) return 'Black wins';
              if (winner === 2) return 'White wins';
              return current === 1 ? 'Black to move' : 'White to move';
            }}

            function draw() {{
              ctx.clearRect(0, 0, canvas.width, canvas.height);
              for (let i = 0; i < size; i++) {{
                ctx.beginPath();
                ctx.moveTo(gap, gap + i * gap);
                ctx.lineTo(gap * (size - 1), gap + i * gap);
                ctx.strokeStyle = 'rgba(30,50,70,.45)';
                ctx.stroke();
                ctx.beginPath();
                ctx.moveTo(gap + i * gap, gap);
                ctx.lineTo(gap + i * gap, gap * (size - 1));
                ctx.stroke();
              }}
              for (let y = 0; y < size; y++) {{
                for (let x = 0; x < size; x++) {{
                  if (!board[y][x]) continue;
                  ctx.beginPath();
                  ctx.arc(gap + x * gap, gap + y * gap, 18, 0, Math.PI * 2);
                  const gradient = ctx.createRadialGradient(gap + x * gap - 6, gap + y * gap - 6, 4, gap + x * gap, gap + y * gap, 18);
                  if (board[y][x] === 1) {{
                    gradient.addColorStop(0, '#555');
                    gradient.addColorStop(1, '#111');
                  }} else {{
                    gradient.addColorStop(0, '#fff');
                    gradient.addColorStop(1, '#d7d7d7');
                  }}
                  ctx.fillStyle = gradient;
                  ctx.fill();
                }}
              }}
              document.getElementById('status').textContent = statusText();
            }}

            function checkWinner(x, y, color) {{
              const dirs = [[1,0],[0,1],[1,1],[1,-1]];
              for (const [dx, dy] of dirs) {{
                let count = 1;
                for (const dir of [-1, 1]) {{
                  let nx = x + dx * dir;
                  let ny = y + dy * dir;
                  while (nx >= 0 && ny >= 0 && nx < size && ny < size && board[ny][nx] === color) {{
                    count++;
                    nx += dx * dir;
                    ny += dy * dir;
                  }}
                }}
                if (count >= 5) return true;
              }}
              return false;
            }}

            canvas.addEventListener('click', (event) => {{
              if (winner) return;
              const rect = canvas.getBoundingClientRect();
              const scaleX = canvas.width / rect.width;
              const scaleY = canvas.height / rect.height;
              const x = Math.round(((event.clientX - rect.left) * scaleX - gap) / gap);
              const y = Math.round(((event.clientY - rect.top) * scaleY - gap) / gap);
              if (x < 0 || y < 0 || x >= size || y >= size || board[y][x]) return;
              board[y][x] = current;
              if (checkWinner(x, y, current)) {{
                winner = current;
              }} else {{
                current = current === 1 ? 2 : 1;
              }}
              draw();
            }});

            function resetGame() {{
              for (let y = 0; y < size; y++) {{
                for (let x = 0; x < size; x++) board[y][x] = 0;
              }}
              current = 1;
              winner = 0;
              draw();
            }}

            resetGame();
          </script>
        </body>
        </html>
        """

    def build_error_html(self, failed_url: str) -> str:
        escaped_url = html.escape(failed_url)
        retry_url = html.escape(failed_url, quote=True)
        return f"""
        <!doctype html>
        <html lang="zh-CN">
        <head>
          <meta charset="utf-8">
          <title>{ui_text('error_title')}</title>
          <style>
            body {{ margin: 0; font-family: "Segoe UI", "Microsoft YaHei UI", sans-serif; background: linear-gradient(180deg, #f8fbff 0%, #e1efff 100%); color: #16324d; }}
            .wrap {{ max-width: 860px; margin: 0 auto; padding: 56px 24px 80px; }}
            .card {{ background: rgba(255,255,255,0.88); border: 1px solid rgba(126,188,243,0.35); border-radius: 22px; padding: 24px; box-shadow: 0 18px 34px rgba(34, 98, 158, 0.11); }}
            .actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 24px; }}
            .button {{ display: inline-block; text-decoration: none; background: #8bc3f8; color: #0e2e4a; padding: 11px 16px; border-radius: 12px; font-weight: 700; }}
            .hint {{ margin-top: 22px; font-size: 22px; font-weight: 800; color: #0e58a0; }}
            code {{ display: inline-block; margin-top: 10px; padding: 10px 12px; background: #eef6ff; border-radius: 10px; }}
          </style>
        </head>
        <body>
          <div class="wrap">
            <div class="card">
              <h1>{ui_text('error_title')}</h1>
              <p>{ui_text('error_subtitle')}</p>
              <code>{escaped_url}</code>
              <div class="actions">
                <a class="button" href="{retry_url}">{ui_text('error_retry')}</a>
                <a class="button" href="xh://settings">{ui_text('error_settings')}</a>
                <a class="button" href="xh://gomoku">{ui_text('gomoku_title')}</a>
              </div>
              <div class="hint">{ui_text('error_gomoku')}</div>
            </div>
          </div>
        </body>
        </html>
        """

    def show_error_page(self, view: BrowserView) -> None:
        failed_url = view.url().toString() or view.display_url()
        virtual_url = f"xh://error?target={quote(failed_url, safe='')}"
        view.load_internal(virtual_url, ui_text("error_title"), self.build_error_html(failed_url))
        self.update_tab(view)
        self.statusBar().showMessage(ui_text("status_load_failed"), 3000)

    def handle_internal_request(self, view: BrowserView, url: QUrl) -> None:
        host = url.host()
        query = parse_qs(urlsplit(url.toString()).query)

        if host == "settings":
            action = query.get("action", [""])[0]
            language_code = query.get("lang", [""])[0]
            if action == "language" and language_code:
                self.change_language(language_code)
                return
            if action == "general":
                self.open_general_settings()
            elif action == "history":
                self.manage_history()
            elif action == "downloads":
                self.manage_downloads()
            elif action == "bookmarks":
                self.manage_bookmarks()
            elif action == "passwords":
                self.manage_passwords()
            view.load_internal("xh://settings", ui_text("settings"), self.build_settings_html())
            self.update_tab(view)
            return

        if host == "go":
            view.load_internal("xh://go", "XH-CODEX", self.build_go_html())
            self.update_tab(view)
            return

        if host == "gomoku":
            view.load_internal("xh://gomoku", ui_text("gomoku_title"), self.build_gomoku_html())
            self.update_tab(view)
            return

        if host == "error":
            target = query.get("target", [""])[0]
            view.load_internal("xh://error", ui_text("error_title"), self.build_error_html(target))
            self.update_tab(view)
            return

        QMessageBox.information(self, APP_NAME, ui_text("unimplemented_internal", url=url.toString()))

    def open_general_settings(self) -> None:
        dialog = GeneralSettingsDialog(self.settings_data, self)
        if dialog.exec():
            self.settings_data = dialog.payload()
            self.store.save_settings(self.settings_data)
            self.statusBar().showMessage(ui_text("status_settings_saved"), 2500)
            if view := self.current_view():
                if view.display_url().startswith("xh://settings"):
                    self.handle_internal_request(view, QUrl("xh://settings"))

    def add_current_bookmark(self) -> None:
        view = self.current_view()
        if not view:
            return
        url = view.url().toString()
        if not url or url.startswith("xh://"):
            QMessageBox.information(self, APP_NAME, "当前页面不支持收藏。")
            return
        dialog = BookmarkEditDialog(self, {"title": view.title() or url, "url": url})
        if dialog.exec():
            self.bookmarks.append(dialog.payload())
            self.store.save_bookmarks(self.bookmarks)
            self.statusBar().showMessage(ui_text("status_bookmark_added"), 2000)

    def populate_bookmarks_menu(self) -> None:
        self.bookmarks_menu.clear()
        self.bookmarks_menu.addAction(ui_text("bookmark"), self.add_current_bookmark)
        self.bookmarks_menu.addAction(ui_text("dialog_manage_bookmarks"), self.manage_bookmarks)
        self.bookmarks_menu.addSeparator()
        if not self.bookmarks:
            action = QAction(ui_text("bookmarks_empty"), self)
            action.setEnabled(False)
            self.bookmarks_menu.addAction(action)
            return
        for bookmark in self.bookmarks[:12]:
            self.bookmarks_menu.addAction(bookmark["title"], lambda checked=False, url=bookmark["url"]: self.load_address(url))

    def manage_bookmarks(self) -> None:
        dialog = BookmarkManagerDialog(self.bookmarks, self)
        dialog.open_requested.connect(lambda url: self.load_address(url))
        if dialog.exec():
            self.bookmarks = dialog.bookmarks
            self.store.save_bookmarks(self.bookmarks)
            self.statusBar().showMessage(ui_text("status_bookmarks_updated"), 2000)
            if view := self.current_view():
                if view.display_url().startswith("xh://settings"):
                    self.handle_internal_request(view, QUrl("xh://settings"))

    def save_current_site_password(self) -> None:
        view = self.current_view()
        if not view:
            return
        origin = origin_from_url(view.url())
        if not origin:
            QMessageBox.information(self, APP_NAME, "当前页面不是普通网站，无法保存密码。")
            return
        username, ok = QInputDialog.getText(self, "用户名", "请输入用户名：")
        if not ok:
            return
        password, ok = QInputDialog.getText(self, "密码", "请输入密码：", QLineEdit.Password)
        if not ok or not password:
            return
        record = {
            "id": uuid.uuid4().hex,
            "origin": origin,
            "username": username.strip(),
            "password": password,
            "notes": "",
        }
        self.password_records = [item for item in self.password_records if item["origin"] != origin]
        self.password_records.append(record)
        self._save_password_records()
        self.statusBar().showMessage(ui_text("status_password_saved"), 2000)

    def manage_passwords(self) -> None:
        dialog = PasswordManagerDialog(self.password_records, self)
        dialog.open_requested.connect(lambda url: self.load_address(url))
        if dialog.exec():
            self.password_records = dialog.passwords
            self._save_password_records()
            self.statusBar().showMessage(ui_text("status_passwords_updated"), 2000)
            if view := self.current_view():
                if view.display_url().startswith("xh://settings"):
                    self.handle_internal_request(view, QUrl("xh://settings"))

    def manage_history(self) -> None:
        dialog = HistoryManagerDialog(self.history_records, self)
        dialog.open_requested.connect(lambda url: self.load_address(url))
        if dialog.exec():
            self.history_records = dialog.history_records
            self.store.save_history(self.history_records)
            if view := self.current_view():
                if view.display_url().startswith("xh://settings"):
                    self.handle_internal_request(view, QUrl("xh://settings"))

    def clear_history(self) -> None:
        self.history_records = []
        self.store.save_history(self.history_records)
        self.statusBar().showMessage(ui_text("status_history_cleared"), 2000)
        if view := self.current_view():
            if view.display_url().startswith("xh://settings"):
                self.handle_internal_request(view, QUrl("xh://settings"))

    def manage_downloads(self) -> None:
        dialog = DownloadsManagerDialog(self.download_records, self)
        dialog.open_requested.connect(lambda url: self.load_address(url))
        dialog.reveal_requested.connect(self.reveal_download_path)
        if dialog.exec():
            self.download_records = dialog.download_records
            self.store.save_downloads(self.download_records)
            if view := self.current_view():
                if view.display_url().startswith("xh://settings"):
                    self.handle_internal_request(view, QUrl("xh://settings"))

    def open_download_folder(self) -> None:
        download_dir = self.default_download_directory()
        download_dir.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(download_dir)))

    def reveal_download_path(self, path_text: str) -> None:
        if not path_text:
            return
        path = Path(path_text)
        target = path if path.is_dir() else path.parent
        if target.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))

    def default_download_directory(self) -> Path:
        qt_dir = QStandardPaths.writableLocation(QStandardPaths.DownloadLocation)
        if qt_dir:
            return Path(qt_dir)
        fallback = self.store.root / "downloads"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback

    def record_history(self, view: BrowserView) -> None:
        current_url = view.url()
        if current_url.scheme() not in {"http", "https"}:
            return
        record = {
            "id": uuid.uuid4().hex,
            "title": view.title().strip() or current_url.toString(),
            "url": current_url.toString(),
            "visited_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        filtered = [item for item in self.history_records if item.get("url") != record["url"]]
        self.history_records = [record] + filtered[:299]
        self.store.save_history(self.history_records)

    def handle_download_requested(self, request: QWebEngineDownloadRequest) -> None:
        download_dir = self.default_download_directory()
        download_dir.mkdir(parents=True, exist_ok=True)
        file_name = request.downloadFileName() or request.suggestedFileName() or f"download-{request.id()}"
        request.setDownloadDirectory(str(download_dir))
        request.setDownloadFileName(file_name)

        record = {
            "id": str(request.id()),
            "url": request.url().toString(),
            "file_name": file_name,
            "path": str(download_dir / file_name),
            "status": "starting",
            "received_bytes": 0,
            "total_bytes": 0,
            "progress_text": "0%",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._upsert_download_record(record)
        self.active_downloads[request.id()] = request

        request.receivedBytesChanged.connect(lambda req=request: self.update_download_progress(req))
        request.totalBytesChanged.connect(lambda req=request: self.update_download_progress(req))
        request.stateChanged.connect(lambda _state, req=request: self.update_download_state(req))
        request.isFinishedChanged.connect(lambda req=request: self.finish_download(req))
        request.accept()
        self.statusBar().showMessage(ui_text("status_download_started", name=file_name), 3000)

    def _upsert_download_record(self, record: dict[str, Any]) -> None:
        existing = [item for item in self.download_records if item.get("id") != record["id"]]
        self.download_records = [record] + existing[:199]
        self.store.save_downloads(self.download_records)

    def _find_download_record(self, download_id: str) -> dict[str, Any] | None:
        for item in self.download_records:
            if item.get("id") == download_id:
                return item
        return None

    def update_download_progress(self, request: QWebEngineDownloadRequest) -> None:
        record = self._find_download_record(str(request.id()))
        if not record:
            return
        received = int(request.receivedBytes())
        total = int(request.totalBytes())
        if total > 0:
            progress_text = f"{int((received / total) * 100)}%"
        else:
            progress_text = f"{round(received / 1024 / 1024, 2)} MB"
        record["received_bytes"] = received
        record["total_bytes"] = total
        record["progress_text"] = progress_text
        self.store.save_downloads(self.download_records)

    def update_download_state(self, request: QWebEngineDownloadRequest) -> None:
        record = self._find_download_record(str(request.id()))
        if not record:
            return
        state_map = {
            QWebEngineDownloadRequest.DownloadRequested: "requested",
            QWebEngineDownloadRequest.DownloadInProgress: "in_progress",
            QWebEngineDownloadRequest.DownloadCompleted: "completed",
            QWebEngineDownloadRequest.DownloadCancelled: "cancelled",
            QWebEngineDownloadRequest.DownloadInterrupted: "interrupted",
        }
        record["status"] = state_map.get(request.state(), str(int(request.state())))
        self.store.save_downloads(self.download_records)

    def finish_download(self, request: QWebEngineDownloadRequest) -> None:
        self.update_download_progress(request)
        self.update_download_state(request)
        record = self._find_download_record(str(request.id()))
        if record:
            self.statusBar().showMessage(
                ui_text(
                    "status_download_finished",
                    status=record.get("status", "finished"),
                    name=record.get("file_name", ""),
                ),
                4000,
            )
        self.active_downloads.pop(request.id(), None)
        if view := self.current_view():
            if view.display_url().startswith("xh://settings"):
                self.handle_internal_request(view, QUrl("xh://settings"))

    def autofill_for_view(self, view: BrowserView) -> None:
        if view.display_url().startswith("xh://"):
            return
        origin = origin_from_url(view.url())
        if not origin:
            return
        record = next((item for item in self.password_records if item["origin"] == origin), None)
        if not record:
            return
        payload = json.dumps({"username": record["username"], "password": record["password"]}, ensure_ascii=False)
        script = f"""
        (() => {{
          const data = {payload};
          const passwordInput = document.querySelector('input[type="password"]:not([disabled])');
          if (!passwordInput) return false;
          const selectors = ['input[autocomplete="username"]','input[type="email"]','input[name*="user" i]','input[name*="mail" i]','input[id*="user" i]','input[id*="mail" i]','input[type="text"]'];
          let usernameInput = null;
          for (const selector of selectors) {{
            usernameInput = document.querySelector(selector);
            if (usernameInput && !usernameInput.disabled) break;
          }}
          if (usernameInput && !usernameInput.value) {{
            usernameInput.value = data.username;
            usernameInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
          }}
          if (!passwordInput.value) {{
            passwordInput.value = data.password;
            passwordInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
          }}
          return true;
        }})();
        """
        view.page().runJavaScript(script)


class EnhancedBrowserWindow(BrowserWindow):
    def __init__(self) -> None:
        self.address_model: QStringListModel | None = None
        self.address_completer: QCompleter | None = None
        self.recent_tabs_menu = None
        super().__init__()
        self.update_address_suggestions()
        self._apply_zoom_to_all_views()

    def _load_password_records(self) -> list[dict[str, str]]:
        decrypted: list[dict[str, str]] = []
        for record in self.store.load_passwords():
            if not isinstance(record, dict):
                continue
            try:
                decrypted.append(
                    {
                        "id": str(record.get("id") or uuid.uuid4().hex),
                        "origin": str(record.get("origin") or ""),
                        "username": str(record.get("username") or ""),
                        "password": unprotect_text(record.get("password", "")),
                        "notes": str(record.get("notes") or ""),
                    }
                )
            except Exception:
                continue
        return decrypted

    def change_language(self, language_code: str) -> None:
        super().change_language(language_code)
        self.update_address_suggestions()

    def _ensure_address_completer(self) -> None:
        if self.address_model is None:
            self.address_model = QStringListModel(self)
            self.address_completer = QCompleter(self.address_model, self)
            self.address_completer.setCaseSensitivity(Qt.CaseInsensitive)
            self.address_completer.setFilterMode(Qt.MatchContains)
            self.address_completer.setCompletionMode(QCompleter.PopupCompletion)
            self.address_completer.activated.connect(self._on_address_completion_selected)
        if self.address_bar is not None and self.address_completer is not None:
            self.address_bar.setCompleter(self.address_completer)

    def _on_address_completion_selected(self, text: str) -> None:
        target = extract_completion_target(text)
        self.address_bar.setText(target)
        self.load_address(target)

    def update_address_suggestions(self) -> None:
        self._ensure_address_completer()
        if self.address_model is None:
            return
        seen: set[str] = set()
        suggestions: list[str] = []

        def add_candidate(text: str) -> None:
            candidate = text.strip()
            if candidate and candidate not in seen:
                seen.add(candidate)
                suggestions.append(candidate)

        add_candidate(ui_text("address_internal_go"))
        add_candidate(ui_text("address_internal_settings"))
        add_candidate(ui_text("address_internal_gomoku"))
        add_candidate(str(self.settings_data.get("homepage", "")))
        for collection in (self.bookmarks, self.history_records, self.download_records, self.settings_data.get("recently_closed_tabs", [])):
            for item in collection[:200]:
                if not isinstance(item, dict):
                    continue
                title = str(item.get("title") or item.get("file_name") or "").strip()
                url = str(item.get("url") or "").strip()
                if title and url:
                    add_candidate(f"{title} :: {url}")
                add_candidate(url)
        self.address_model.setStringList(suggestions[:400])

    def current_zoom_percent(self) -> int:
        try:
            return int(self.settings_data.get("default_zoom", 100))
        except (TypeError, ValueError):
            return 100

    def _apply_zoom_to_view(self, view: BrowserView) -> None:
        view.setZoomFactor(self.current_zoom_percent() / 100)

    def _apply_zoom_to_all_views(self) -> None:
        for index in range(self.tabs.count()):
            widget = self.tabs.widget(index)
            if isinstance(widget, BrowserView):
                self._apply_zoom_to_view(widget)

    def set_default_zoom(self, percent: int) -> None:
        bounded = max(50, min(200, percent))
        self.settings_data["default_zoom"] = bounded
        self.store.save_settings(self.settings_data)
        self._apply_zoom_to_all_views()
        self.statusBar().showMessage(ui_text("status_zoom_changed", percent=bounded), 2000)
        self.refresh_current_internal_page()

    def change_zoom(self, delta: int) -> None:
        self.set_default_zoom(self.current_zoom_percent() + delta)

    def reset_zoom(self) -> None:
        self.set_default_zoom(100)

    def _build_app_menu(self) -> None:
        menu_bar = self.menuBar()
        menu_bar.clear()

        file_menu = menu_bar.addMenu(ui_text("menu_file"))
        file_menu.addAction(ui_text("new_tab"), self.new_tab)
        file_menu.addAction(ui_text("close_tab"), self.close_current_tab)
        file_menu.addSeparator()
        file_menu.addAction(ui_text("exit"), self.close)

        navigate_menu = menu_bar.addMenu(ui_text("menu_navigate"))
        navigate_menu.addAction(ui_text("back"), self.go_back)
        navigate_menu.addAction(ui_text("forward"), self.go_forward)
        navigate_menu.addAction(ui_text("refresh"), self.reload_page)
        navigate_menu.addAction(ui_text("home"), self.go_home)

        view_menu = menu_bar.addMenu(ui_text("menu_view"))
        view_menu.addAction(ui_text("action_zoom_in"), lambda: self.change_zoom(10))
        view_menu.addAction(ui_text("action_zoom_out"), lambda: self.change_zoom(-10))
        view_menu.addAction(ui_text("action_zoom_reset"), self.reset_zoom)
        view_menu.addSeparator()
        view_menu.addAction(ui_text("action_reader"), self.toggle_reader_mode)

        history_menu = menu_bar.addMenu(ui_text("menu_history"))
        history_menu.addAction(ui_text("open_history"), self.manage_history)
        history_menu.addAction(ui_text("restore_last_tab"), self.restore_last_closed_tab)
        self.recent_tabs_menu = history_menu.addMenu(ui_text("recent_tabs"))
        self.recent_tabs_menu.aboutToShow.connect(self.populate_recent_tabs_menu)
        history_menu.addSeparator()
        history_menu.addAction(ui_text("clear_history"), self.clear_history)

        self.bookmarks_menu = menu_bar.addMenu(ui_text("menu_bookmarks"))
        self.bookmarks_menu.aboutToShow.connect(self.populate_bookmarks_menu)

        downloads_menu = menu_bar.addMenu(ui_text("menu_downloads"))
        downloads_menu.addAction(ui_text("open_downloads"), self.manage_downloads)
        downloads_menu.addAction(ui_text("open_download_folder"), self.open_download_folder)

        passwords_menu = menu_bar.addMenu(ui_text("menu_passwords"))
        passwords_menu.addAction(ui_text("save_current_password"), self.save_current_site_password)
        passwords_menu.addAction(ui_text("manage_passwords"), self.manage_passwords)

        settings_menu = menu_bar.addMenu(ui_text("menu_settings"))
        settings_menu.addAction(ui_text("open_settings"), self.open_settings_page)
        settings_menu.addAction(ui_text("edit_basics"), self.open_general_settings)
        theme_menu = settings_menu.addMenu(ui_text("settings_theme"))
        for code in THEMES:
            theme_menu.addAction(theme_label(code), lambda checked=False, theme_code=code: self.change_theme(theme_code))
        language_menu = settings_menu.addMenu(ui_text("settings_language"))
        for code, label in LANGUAGE_OPTIONS:
            language_menu.addAction(label, lambda checked=False, language_code=code: self.change_language(language_code))

    def _build_nav_toolbar(self) -> None:
        self._ensure_address_completer()
        nav_bar = QToolBar(ui_text("navigation"), self)
        nav_bar.setMovable(False)
        self.addToolBar(nav_bar)
        self.nav_bar = nav_bar

        actions = [
            (ui_text("back"), self.go_back),
            (ui_text("forward"), self.go_forward),
            (ui_text("refresh"), self.reload_page),
            (ui_text("home"), self.go_home),
            (ui_text("new_tab"), self.new_tab),
            (ui_text("bookmark"), self.add_current_bookmark),
            (ui_text("action_reader"), self.toggle_reader_mode),
            (ui_text("settings"), self.open_settings_page),
        ]
        for text, handler in actions:
            action = QAction(text, self)
            action.triggered.connect(handler)
            nav_bar.addAction(action)
        self.address_bar.setPlaceholderText(ui_text("address_placeholder"))
        nav_bar.addWidget(self.address_bar)

    def _apply_theme(self) -> None:
        theme = THEMES.get(str(self.settings_data.get("theme", "sky")), THEMES["sky"])
        field_background = "#1f2630" if self.settings_data.get("theme") == "graphite" else "#ffffff"
        self.setStyleSheet(
            f"""
            QMainWindow, QDialog {{
                background: {theme['window']};
                color: {theme['text']};
            }}
            QMenuBar, QMenu {{
                background: {theme['menu']};
                color: {theme['text']};
            }}
            QMenuBar::item:selected, QMenu::item:selected {{
                background: {theme['menu_hover']};
            }}
            QToolBar {{
                background: {theme['toolbar']};
                border-bottom: 1px solid {theme['toolbar_border']};
                spacing: 6px;
                padding: 6px;
            }}
            QLineEdit, QTextEdit, QTableWidget, QComboBox {{
                background: {field_background};
                color: {theme['text']};
                border: 1px solid {theme['field_border']};
                border-radius: 6px;
                padding: 6px;
            }}
            QPushButton {{
                background: {theme['button']};
                border: 0;
                border-radius: 6px;
                color: {theme['button_text']};
                padding: 7px 12px;
            }}
            QPushButton:hover {{
                background: {theme['button_hover']};
            }}
            QProgressBar {{
                border: 1px solid {theme['field_border']};
                border-radius: 6px;
                background: {field_background};
                color: {theme['text']};
                text-align: center;
            }}
            QProgressBar::chunk {{
                background: {theme['button']};
                border-radius: 5px;
            }}
            QTabBar::tab {{
                background: {theme['tab']};
                color: {theme['text']};
                border: 1px solid {theme['tab_border']};
                padding: 8px 14px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }}
            QTabBar::tab:selected {{
                background: {theme['tab_selected']};
            }}
            """
        )

    def add_tab(self, url: QUrl | None = None) -> BrowserView:
        view = BrowserView(self.profile, self)
        index = self.tabs.addTab(view, ui_text("tab_new"))
        self.tabs.setCurrentIndex(index)
        self._apply_zoom_to_view(view)

        view.urlChanged.connect(lambda qurl, current=view: self.on_url_changed(current, qurl))
        view.titleChanged.connect(lambda _title, current=view: self.update_tab(current))
        view.loadFinished.connect(lambda ok, current=view: self.on_load_finished(current, ok))
        view.iconChanged.connect(lambda _icon, current=view: self.update_tab(current))
        view.internal_navigation_requested.connect(lambda internal, current=view: self.handle_internal_request(current, internal))

        target = url or QUrl(self.settings_data["homepage"])
        if target.scheme() == "xh":
            self.handle_internal_request(view, target)
        else:
            view.load_external(target)
        return view

    def go_home(self) -> None:
        if view := self.current_view():
            self.load_address(self.settings_data["homepage"], view)

    def load_address_from_bar(self) -> None:
        current = self.current_view()
        if current:
            target = extract_completion_target(self.address_bar.text())
            self.address_bar.setText(target)
            self.load_address(target, current)

    def close_tab(self, index: int) -> None:
        widget = self.tabs.widget(index)
        if isinstance(widget, BrowserView):
            self.remember_closed_tab(widget)
        if self.tabs.count() == 1:
            self.close()
            return
        self.tabs.removeTab(index)
        if widget:
            widget.deleteLater()

    def remember_closed_tab(self, view: BrowserView) -> None:
        url = view.display_url()
        if not url:
            return
        entry = {
            "title": view.display_title(),
            "url": url,
            "closed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        existing = [item for item in self.settings_data.get("recently_closed_tabs", []) if item.get("url") != url]
        self.settings_data["recently_closed_tabs"] = [entry] + existing[:19]
        self.store.save_settings(self.settings_data)
        self.update_address_suggestions()

    def restore_last_closed_tab(self, index: int = 0) -> None:
        tabs = self.settings_data.get("recently_closed_tabs", [])
        if not tabs or index < 0 or index >= len(tabs):
            return
        entry = tabs.pop(index)
        self.store.save_settings(self.settings_data)
        self.add_tab(QUrl(entry.get("url", self.settings_data["homepage"])))
        self.statusBar().showMessage(ui_text("status_tab_restored"), 2500)
        self.update_address_suggestions()
        self.refresh_current_internal_page()

    def populate_recent_tabs_menu(self) -> None:
        if self.recent_tabs_menu is None:
            return
        self.recent_tabs_menu.clear()
        recent_tabs = self.settings_data.get("recently_closed_tabs", [])
        if not recent_tabs:
            action = QAction(ui_text("no_recent_tabs"), self)
            action.setEnabled(False)
            self.recent_tabs_menu.addAction(action)
            return
        for index, item in enumerate(recent_tabs[:12]):
            label = str(item.get("title") or item.get("url") or ui_text("tab_new"))
            self.recent_tabs_menu.addAction(label, lambda checked=False, tab_index=index: self.restore_last_closed_tab(tab_index))

    def change_theme(self, theme_code: str) -> None:
        if theme_code not in THEMES:
            return
        self.settings_data["theme"] = theme_code
        self.store.save_settings(self.settings_data)
        self._apply_theme()
        self.statusBar().showMessage(ui_text("status_theme_changed"), 2000)
        self.refresh_current_internal_page()

    def _reader_extraction_script(self) -> str:
        return """
        (() => {
          const root = document.querySelector('article, main, [role="main"]') || document.body;
          const nodes = Array.from(root.querySelectorAll('h1,h2,h3,p,li,blockquote,pre'));
          let blocks = nodes
            .map(node => ({ tag: node.tagName.toLowerCase(), text: (node.innerText || '').trim() }))
            .filter(item => item.text.length > 0)
            .slice(0, 220);
          if (!blocks.length) {
            blocks = (root.innerText || '')
              .split(/\\n{2,}/)
              .map(text => text.trim())
              .filter(Boolean)
              .slice(0, 80)
              .map(text => ({ tag: 'p', text }));
          }
          return {
            title: document.title || location.href,
            source_url: location.href,
            blocks
          };
        })();
        """

    def toggle_reader_mode(self) -> None:
        view = self.current_view()
        if not view:
            return
        if view.display_url().startswith("xh://reader"):
            source_url = (view.reader_state or {}).get("source_url", "")
            if source_url:
                view.load_external(QUrl(source_url))
                self.statusBar().showMessage(ui_text("status_reader_closed"), 2000)
            return
        if view.url().scheme() not in {"http", "https"}:
            QMessageBox.information(self, APP_NAME, ui_text("message_reader_unavailable"))
            return
        view.page().runJavaScript(self._reader_extraction_script(), lambda result, current=view: self._open_reader_snapshot(current, result))

    def _open_reader_snapshot(self, view: BrowserView, result: Any) -> None:
        if not isinstance(result, dict):
            QMessageBox.information(self, APP_NAME, ui_text("message_reader_empty"))
            return
        blocks = result.get("blocks", [])
        if not isinstance(blocks, list) or not blocks:
            QMessageBox.information(self, APP_NAME, ui_text("message_reader_empty"))
            return
        snapshot = {
            "title": str(result.get("title") or view.title() or view.url().toString()),
            "source_url": str(result.get("source_url") or view.url().toString()),
            "blocks": [
                {
                    "tag": str(item.get("tag") or "p").lower(),
                    "text": str(item.get("text") or "").strip(),
                }
                for item in blocks
                if isinstance(item, dict) and str(item.get("text") or "").strip()
            ],
        }
        if not snapshot["blocks"]:
            QMessageBox.information(self, APP_NAME, ui_text("message_reader_empty"))
            return
        view.reader_state = snapshot
        reader_url = f"xh://reader?source={quote(snapshot['source_url'], safe='')}"
        view.load_internal(reader_url, ui_text("reader_title"), self.build_reader_html(snapshot))
        self.update_tab(view)
        self.statusBar().showMessage(ui_text("status_reader_ready"), 2000)

    def build_reader_html(self, snapshot: dict[str, Any]) -> str:
        allowed_tags = {"h1", "h2", "h3", "p", "blockquote", "pre", "li"}
        blocks_html = []
        for item in snapshot.get("blocks", []):
            tag = str(item.get("tag") or "p").lower()
            if tag not in allowed_tags:
                tag = "p"
            text = html.escape(str(item.get("text") or ""))
            if tag == "li":
                tag = "p"
            blocks_html.append(f"<{tag}>{text}</{tag}>")
        content = "".join(blocks_html) or f"<p>{ui_text('reader_empty')}</p>"
        source_url = html.escape(str(snapshot.get("source_url") or ""), quote=True)
        title = html.escape(str(snapshot.get("title") or ui_text("reader_title")))
        theme = THEMES.get(str(self.settings_data.get("theme", "sky")), THEMES["sky"])
        return f"""
        <!doctype html>
        <html lang="zh-CN">
        <head>
          <meta charset="utf-8">
          <title>{title}</title>
          <style>
            body {{
              margin: 0;
              background: {theme['window']};
              color: {theme['text']};
              font-family: "Segoe UI", "Microsoft YaHei UI", sans-serif;
            }}
            .wrap {{ max-width: 860px; margin: 0 auto; padding: 44px 22px 80px; }}
            .top {{ display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 26px; }}
            .button {{ display: inline-block; text-decoration: none; background: {theme['button']}; color: {theme['button_text']}; padding: 10px 14px; border-radius: 12px; font-weight: 700; }}
            article {{ background: rgba(255,255,255,0.82); border-radius: 24px; padding: 28px; box-shadow: 0 18px 34px rgba(34, 98, 158, 0.11); line-height: 1.9; }}
            h1, h2, h3 {{ line-height: 1.35; }}
            pre {{ white-space: pre-wrap; }}
          </style>
        </head>
        <body>
          <div class="wrap">
            <div class="top">
              <div>
                <div style="font-size:12px;letter-spacing:.12em;text-transform:uppercase;">{ui_text('reader_title')}</div>
                <h1>{title}</h1>
              </div>
              <div style="display:flex;gap:10px;flex-wrap:wrap;">
                <a class="button" href="xh://reader?action=exit">{ui_text('reader_back')}</a>
                <a class="button" href="{source_url}">{ui_text('reader_refresh')}</a>
              </div>
            </div>
            <article>{content}</article>
          </div>
        </body>
        </html>
        """

    def build_settings_html(self) -> str:
        homepage = html.escape(str(self.settings_data.get("homepage", "")))
        search_template = html.escape(str(self.settings_data.get("search_template", "")))
        current_language = html.escape(dict(LANGUAGE_OPTIONS).get(self.settings_data.get("language", "zh-CN"), "zh-CN"))
        current_theme = html.escape(theme_label(str(self.settings_data.get("theme", "sky"))))
        zoom_percent = self.current_zoom_percent()
        language_links = " ".join(
            f"<a class='chip' href='xh://settings?action=language&lang={code}'>{html.escape(label)}</a>"
            for code, label in LANGUAGE_OPTIONS
        )
        theme_links = " ".join(
            f"<a class='chip' href='xh://settings?action=theme&value={code}'>{html.escape(theme_label(code))}</a>"
            for code in THEMES
        )
        zoom_links = " ".join(
            f"<a class='chip' href='xh://settings?action=zoom_set&value={value}'>{value}%</a>"
            for value in (90, 100, 110, 125, 150)
        )
        grouped_bookmarks: dict[str, int] = {}
        for bookmark in self.bookmarks:
            grouped_bookmarks[bookmark_group_name(bookmark)] = grouped_bookmarks.get(bookmark_group_name(bookmark), 0) + 1
        bookmark_groups = "".join(
            f"<li>{html.escape(group)} · {count}</li>" for group, count in sorted(grouped_bookmarks.items())
        ) or f"<li>{ui_text('bookmarks_empty')}</li>"
        recent_tabs = "".join(
            f"<li><a href='xh://settings?action=restore_tab&index={index}'>{html.escape(str(item.get('title') or item.get('url') or ''))}</a></li>"
            for index, item in enumerate(self.settings_data.get("recently_closed_tabs", [])[:8])
        ) or f"<li>{ui_text('no_recent_tabs')}</li>"
        return f"""
        <!doctype html>
        <html lang="zh-CN">
        <head>
          <meta charset="utf-8">
          <title>{APP_NAME}</title>
          <style>
            body {{
              margin: 0;
              font-family: "Segoe UI", "Microsoft YaHei UI", sans-serif;
              background: linear-gradient(180deg, #f5fbff 0%, #dbefff 100%);
              color: #16324d;
            }}
            .wrap {{ max-width: 1080px; margin: 0 auto; padding: 40px 24px 64px; }}
            h1 {{ margin: 0 0 8px; font-size: 46px; }}
            .sub {{ color: #3b6282; line-height: 1.7; margin-bottom: 26px; }}
            .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; }}
            .card {{ background: rgba(255,255,255,.86); border: 1px solid rgba(126,188,243,.35); border-radius: 20px; padding: 20px; box-shadow: 0 18px 34px rgba(34, 98, 158, 0.11); }}
            .label {{ font-size: 12px; letter-spacing: .12em; text-transform: uppercase; color: #5a88af; margin-bottom: 10px; }}
            .value {{ font-size: 16px; font-weight: 700; word-break: break-word; }}
            .actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 18px; }}
            .button, .chip {{ display: inline-block; text-decoration: none; border-radius: 12px; font-weight: 700; }}
            .button {{ background: #8bc3f8; color: #0e2e4a; padding: 11px 16px; }}
            .chip {{ background: #eef6ff; color: #0e58a0; padding: 8px 12px; }}
            ul {{ margin: 10px 0 0; padding-left: 18px; line-height: 1.75; }}
            a {{ color: #0f57a0; }}
          </style>
        </head>
        <body>
          <div class="wrap">
            <h1>{APP_NAME}</h1>
            <div class="sub">{ui_text('settings_intro')}</div>
            <div class="actions" style="margin-bottom:24px;">
              <a class="button" href="xh://settings?action=general">{ui_text('settings_edit_general')}</a>
              <a class="button" href="xh://settings?action=history">{ui_text('settings_manage_history')}</a>
              <a class="button" href="xh://settings?action=downloads">{ui_text('settings_manage_downloads')}</a>
              <a class="button" href="xh://settings?action=bookmarks">{ui_text('settings_manage_bookmarks')}</a>
              <a class="button" href="xh://settings?action=passwords">{ui_text('settings_manage_passwords')}</a>
              <a class="button" href="xh://settings?action=restore_tab">{ui_text('settings_restore_last_tab')}</a>
              <a class="button" href="xh://settings?action=reader_toggle">{ui_text('settings_toggle_reader')}</a>
            </div>
            <div class="grid">
              <div class="card">
                <div class="label">{ui_text('settings_homepage')}</div>
                <div class="value">{homepage}</div>
                <div class="label" style="margin-top:16px;">{ui_text('settings_search')}</div>
                <div class="value">{search_template}</div>
                <div class="actions">
                  <a class="chip" href="{homepage}">{ui_text('settings_open_home')}</a>
                </div>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_language')}</div>
                <div class="value">{current_language}</div>
                <div class="actions">{language_links}</div>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_theme')}</div>
                <div class="value">{current_theme}</div>
                <div class="actions">{theme_links}</div>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_zoom')}</div>
                <div class="value">{zoom_percent}%</div>
                <div class="actions">
                  <a class="chip" href="xh://settings?action=zoom_out">{ui_text('action_zoom_out')}</a>
                  <a class="chip" href="xh://settings?action=zoom_in">{ui_text('action_zoom_in')}</a>
                  <a class="chip" href="xh://settings?action=zoom_reset">{ui_text('action_zoom_reset')}</a>
                </div>
                <div class="actions">{zoom_links}</div>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_recent_tabs')}</div>
                <div class="value">{len(self.settings_data.get('recently_closed_tabs', []))}</div>
                <ul>{recent_tabs}</ul>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_bookmark_groups')}</div>
                <div class="value">{len(grouped_bookmarks)}</div>
                <ul>{bookmark_groups}</ul>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_bookmarks')}</div>
                <div class="value">{len(self.bookmarks)}</div>
                <div class="actions"><a class="chip" href="xh://settings?action=bookmarks">{ui_text('settings_manage_bookmarks')}</a></div>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_passwords')}</div>
                <div class="value">{len(self.password_records)}</div>
                <div class="actions"><a class="chip" href="xh://settings?action=passwords">{ui_text('settings_manage_passwords')}</a></div>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_history')}</div>
                <div class="value">{len(self.history_records)}</div>
                <div class="actions"><a class="chip" href="xh://settings?action=history">{ui_text('settings_manage_history')}</a></div>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_downloads')}</div>
                <div class="value">{len(self.download_records)}</div>
                <div class="actions">
                  <a class="chip" href="xh://settings?action=downloads">{ui_text('settings_manage_downloads')}</a>
                  <a class="chip" href="xh://settings?action=open_download_folder">{ui_text('settings_open_download_folder')}</a>
                </div>
              </div>
            </div>
          </div>
        </body>
        </html>
        """

    def build_go_html(self) -> str:
        releases = [
            ("0.1.0", "基础网页访问、标签页和轻量界面"),
            ("0.2.0", "收藏、密码库、xh://settings"),
            ("0.3.0", "下载管理、历史记录、可打包运行"),
            ("0.4.0", "语言切换、xh://go、xh://gomoku、离线错误页"),
            ("0.5.0", "历史搜索、恢复标签、书签分组、密码导入导出、网址联想、主题/缩放/阅读模式"),
        ]
        release_items = "".join(f"<li><strong>{version}</strong> · {html.escape(note)}</li>" for version, note in releases)
        return f"""
        <!doctype html>
        <html lang="zh-CN">
        <head>
          <meta charset="utf-8">
          <title>{APP_NAME}</title>
          <style>
            body {{
              margin: 0;
              font-family: "Segoe UI", "Microsoft YaHei UI", sans-serif;
              background: linear-gradient(180deg, #f5fbff 0%, #dbefff 60%, #cfe6ff 100%);
              color: #17324a;
            }}
            .wrap {{ max-width: 1040px; margin: 0 auto; padding: 48px 24px 64px; }}
            h1 {{ font-size: 54px; margin: 0 0 12px; }}
            .sub {{ font-size: 19px; line-height: 1.7; color: #38607e; max-width: 780px; }}
            .grid {{ display: grid; grid-template-columns: 1.2fr 1fr; gap: 18px; margin-top: 28px; }}
            .card {{ background: rgba(255,255,255,0.82); border: 1px solid rgba(126,188,243,0.35); border-radius: 20px; padding: 20px; box-shadow: 0 18px 34px rgba(34, 98, 158, 0.11); }}
            .label {{ font-size: 12px; text-transform: uppercase; letter-spacing: .12em; color: #5587b3; margin-bottom: 10px; }}
            .actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 22px; }}
            .button {{ display: inline-block; text-decoration: none; background: #8bc3f8; color: #0e2e4a; padding: 11px 16px; border-radius: 12px; font-weight: 700; }}
            ul {{ margin: 0; padding-left: 20px; line-height: 1.8; }}
          </style>
        </head>
        <body>
          <div class="wrap">
            <h1>{ui_text('go_title')}</h1>
            <div class="sub">{ui_text('go_subtitle')}</div>
            <div class="actions">
              <a class="button" href="xh://settings">{ui_text('settings')}</a>
              <a class="button" href="xh://gomoku">{ui_text('gomoku_title')}</a>
              <a class="button" href="{html.escape(self.settings_data['homepage'])}">{ui_text('home')}</a>
            </div>
            <div class="grid">
              <div class="card">
                <div class="label">XH-CODEX</div>
                <div>{ui_text('go_features')}</div>
              </div>
              <div class="card">
                <div class="label">{ui_text('go_release_title')}</div>
                <ul>{release_items}</ul>
                <div style="margin-top:12px;"><strong>Current:</strong> {APP_VERSION}</div>
              </div>
            </div>
          </div>
        </body>
        </html>
        """

    def _build_app_menu(self) -> None:
        super()._build_app_menu()
        extra_menu = self.menuBar().addMenu(ui_text("menu_xh_plus"))
        extra_menu.addAction(ui_text("action_open_notes"), lambda: self.load_address("xh://notes"))
        extra_menu.addAction(ui_text("action_quick_lock"), self.lock_browser_now)
        focus_label = ui_text("action_exit_focus_mode") if self.settings_data.get("focus_mode_enabled", False) else ui_text("action_focus_mode")
        extra_menu.addAction(focus_label, self.toggle_focus_mode)
        block_label = ui_text("action_disable_ad_block") if self.settings_data.get("ad_block_enabled", True) else ui_text("action_enable_ad_block")
        extra_menu.addAction(block_label, self.toggle_ad_block)
        extra_menu.addAction(ui_text("action_capture_page"), self.capture_current_page)

    def _build_nav_toolbar(self) -> None:
        super()._build_nav_toolbar()
        if self.nav_bar is None:
            return
        self.nav_bar.addSeparator()
        for text, handler in (
            (ui_text("action_open_notes"), lambda: self.load_address("xh://notes")),
            (ui_text("action_quick_lock"), self.lock_browser_now),
            (ui_text("action_capture_page"), self.capture_current_page),
        ):
            action = QAction(text, self)
            action.triggered.connect(handler)
            self.nav_bar.addAction(action)

    def _setup_shortcuts(self) -> None:
        super()._setup_shortcuts()
        bindings = [
            ("Ctrl+Alt+L", self.lock_browser_now),
            ("Ctrl+Alt+N", lambda: self.load_address("xh://notes")),
            ("Ctrl+Alt+F", self.toggle_focus_mode),
            ("Ctrl+Alt+S", self.capture_current_page),
            ("Ctrl+Alt+A", self.toggle_ad_block),
        ]
        for sequence, handler in bindings:
            shortcut = QShortcut(QKeySequence(sequence), self)
            shortcut.activated.connect(handler)
            self.shortcuts.append(shortcut)

    def open_command_palette(self) -> None:
        commands: list[dict[str, Any]] = [
            {"title": ui_text("command_open_settings"), "detail": "xh://settings", "action": lambda: self.open_settings_page()},
            {"title": ui_text("command_open_go"), "detail": "xh://go", "action": lambda: self.load_address("xh://go")},
            {"title": ui_text("command_open_gomoku"), "detail": "xh://gomoku", "action": lambda: self.load_address("xh://gomoku")},
            {"title": ui_text("command_open_notes"), "detail": "xh://notes", "action": lambda: self.load_address("xh://notes")},
            {"title": ui_text("command_new_tab"), "detail": ui_text("new_tab"), "action": self.new_tab},
            {"title": ui_text("command_private_tab"), "detail": ui_text("action_private_tab"), "action": self.new_private_tab},
            {"title": ui_text("command_find_in_page"), "detail": ui_text("action_find_in_page"), "action": self.open_find_bar},
            {"title": ui_text("command_tab_search"), "detail": ui_text("action_tab_search"), "action": self.open_tab_search},
            {"title": ui_text("command_restore_session"), "detail": ui_text("action_restore_session"), "action": self.restore_last_session},
            {"title": ui_text("command_toggle_bookmark_bar"), "detail": ui_text("settings_bookmark_bar"), "action": self.toggle_bookmark_bar},
            {"title": ui_text("command_toggle_focus_mode"), "detail": "Ctrl+Alt+F", "action": self.toggle_focus_mode},
            {"title": ui_text("command_quick_lock"), "detail": "Ctrl+Alt+L", "action": self.lock_browser_now},
            {"title": ui_text("command_capture_page"), "detail": "Ctrl+Alt+S", "action": self.capture_current_page},
            {"title": ui_text("command_toggle_ad_block"), "detail": "Ctrl+Alt+A", "action": self.toggle_ad_block},
        ]
        for theme_code in THEMES:
            commands.append(
                {
                    "title": f"{ui_text('command_change_theme')} · {theme_label(theme_code)}",
                    "detail": theme_code,
                    "action": lambda code=theme_code: self.change_theme(code),
                }
            )
        for bookmark in self.bookmarks[:20]:
            commands.append(
                {
                    "title": bookmark.get("title", ""),
                    "detail": bookmark.get("url", ""),
                    "keywords": ui_text("command_open_url"),
                    "action": lambda url=bookmark.get("url", ""): self.load_address(url),
                }
            )
        dialog = CommandPaletteDialog(commands, self)
        if dialog.exec():
            selected = dialog.selected_index()
            if selected >= 0:
                commands[selected]["action"]()

    def build_settings_html(self) -> str:
        base_html = super().build_settings_html()
        notes_text = str(self.settings_data.get("notes_text") or "").strip()
        notes_preview = html.escape(notes_text[:72]).replace("\n", " / ") if notes_text else ui_text("notes_empty")
        extra = f"""
        <div class="card">
          <div class="label">{ui_text('settings_ad_block')}</div>
          <div class="value">{self._settings_state_label(bool(self.settings_data.get('ad_block_enabled', True)))}</div>
          <div style="margin-top:12px;">{ui_text('settings_blocked_requests')}: <strong>{self.blocked_request_count}</strong></div>
          <div class="actions"><a class="chip" href="xh://settings?action=toggle_ad_block">{ui_text('action_disable_ad_block') if self.settings_data.get('ad_block_enabled', True) else ui_text('action_enable_ad_block')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_notes')}</div>
          <div class="value">{notes_preview}</div>
          <div class="actions">
            <a class="chip" href="xh://notes">{ui_text('action_open_notes_page')}</a>
            <a class="chip" href="xh://settings?action=notes">{ui_text('settings_open_notes')}</a>
          </div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_focus_mode')}</div>
          <div class="value">{self._settings_state_label(bool(self.settings_data.get('focus_mode_enabled', False)))}</div>
          <div class="actions"><a class="chip" href="xh://settings?action=toggle_focus_mode">{ui_text('settings_toggle_focus_mode')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_quick_lock')}</div>
          <div class="value">Ctrl+Alt+L</div>
          <div class="actions"><a class="chip" href="xh://settings?action=quick_lock">{ui_text('settings_lock_now')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_capture')}</div>
          <div class="value">Ctrl+Alt+S</div>
          <div class="actions"><a class="chip" href="xh://settings?action=capture_page">{ui_text('settings_capture_page')}</a></div>
        </div>
        """
        return self._inject_settings_cards(base_html, extra)

    def _build_app_menu(self) -> None:
        super()._build_app_menu()
        extra_menu = self.menuBar().addMenu(ui_text("menu_xh_plus"))
        extra_menu.addAction(ui_text("action_open_notes"), lambda: self.load_address("xh://notes"))
        extra_menu.addAction(ui_text("action_quick_lock"), self.lock_browser_now)
        focus_label = ui_text("action_exit_focus_mode") if self.settings_data.get("focus_mode_enabled", False) else ui_text("action_focus_mode")
        extra_menu.addAction(focus_label, self.toggle_focus_mode)
        block_label = ui_text("action_disable_ad_block") if self.settings_data.get("ad_block_enabled", True) else ui_text("action_enable_ad_block")
        extra_menu.addAction(block_label, self.toggle_ad_block)
        extra_menu.addAction(ui_text("action_capture_page"), self.capture_current_page)

    def _build_nav_toolbar(self) -> None:
        super()._build_nav_toolbar()
        if self.nav_bar is None:
            return
        self.nav_bar.addSeparator()
        for text, handler in (
            (ui_text("action_open_notes"), lambda: self.load_address("xh://notes")),
            (ui_text("action_quick_lock"), self.lock_browser_now),
            (ui_text("action_capture_page"), self.capture_current_page),
        ):
            action = QAction(text, self)
            action.triggered.connect(handler)
            self.nav_bar.addAction(action)

    def _setup_shortcuts(self) -> None:
        super()._setup_shortcuts()
        bindings = [
            ("Ctrl+Alt+L", self.lock_browser_now),
            ("Ctrl+Alt+N", lambda: self.load_address("xh://notes")),
            ("Ctrl+Alt+F", self.toggle_focus_mode),
            ("Ctrl+Alt+S", self.capture_current_page),
            ("Ctrl+Alt+A", self.toggle_ad_block),
        ]
        for sequence, handler in bindings:
            shortcut = QShortcut(QKeySequence(sequence), self)
            shortcut.activated.connect(handler)
            self.shortcuts.append(shortcut)

    def open_command_palette(self) -> None:
        commands: list[dict[str, Any]] = [
            {"title": ui_text("command_open_settings"), "detail": "xh://settings", "action": lambda: self.open_settings_page()},
            {"title": ui_text("command_open_go"), "detail": "xh://go", "action": lambda: self.load_address("xh://go")},
            {"title": ui_text("command_open_gomoku"), "detail": "xh://gomoku", "action": lambda: self.load_address("xh://gomoku")},
            {"title": ui_text("command_open_notes"), "detail": "xh://notes", "action": lambda: self.load_address("xh://notes")},
            {"title": ui_text("command_new_tab"), "detail": ui_text("new_tab"), "action": self.new_tab},
            {"title": ui_text("command_private_tab"), "detail": ui_text("action_private_tab"), "action": self.new_private_tab},
            {"title": ui_text("command_find_in_page"), "detail": ui_text("action_find_in_page"), "action": self.open_find_bar},
            {"title": ui_text("command_tab_search"), "detail": ui_text("action_tab_search"), "action": self.open_tab_search},
            {"title": ui_text("command_restore_session"), "detail": ui_text("action_restore_session"), "action": self.restore_last_session},
            {"title": ui_text("command_toggle_bookmark_bar"), "detail": ui_text("settings_bookmark_bar"), "action": self.toggle_bookmark_bar},
            {"title": ui_text("command_toggle_focus_mode"), "detail": "Ctrl+Alt+F", "action": self.toggle_focus_mode},
            {"title": ui_text("command_quick_lock"), "detail": "Ctrl+Alt+L", "action": self.lock_browser_now},
            {"title": ui_text("command_capture_page"), "detail": "Ctrl+Alt+S", "action": self.capture_current_page},
            {"title": ui_text("command_toggle_ad_block"), "detail": "Ctrl+Alt+A", "action": self.toggle_ad_block},
        ]
        for theme_code in THEMES:
            commands.append(
                {
                    "title": f"{ui_text('command_change_theme')} · {theme_label(theme_code)}",
                    "detail": theme_code,
                    "action": lambda code=theme_code: self.change_theme(code),
                }
            )
        for bookmark in self.bookmarks[:20]:
            commands.append(
                {
                    "title": bookmark.get("title", ""),
                    "detail": bookmark.get("url", ""),
                    "keywords": ui_text("command_open_url"),
                    "action": lambda url=bookmark.get("url", ""): self.load_address(url),
                }
            )
        dialog = CommandPaletteDialog(commands, self)
        if dialog.exec():
            selected = dialog.selected_index()
            if selected >= 0:
                commands[selected]["action"]()

    def build_settings_html(self) -> str:
        base_html = super().build_settings_html()
        notes_text = str(self.settings_data.get("notes_text") or "").strip()
        notes_preview = html.escape(notes_text[:72]).replace("\n", " / ") if notes_text else ui_text("notes_empty")
        extra = f"""
        <div class="card">
          <div class="label">{ui_text('settings_ad_block')}</div>
          <div class="value">{self._settings_state_label(bool(self.settings_data.get('ad_block_enabled', True)))}</div>
          <div style="margin-top:12px;">{ui_text('settings_blocked_requests')}: <strong>{self.blocked_request_count}</strong></div>
          <div class="actions"><a class="chip" href="xh://settings?action=toggle_ad_block">{ui_text('action_disable_ad_block') if self.settings_data.get('ad_block_enabled', True) else ui_text('action_enable_ad_block')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_notes')}</div>
          <div class="value">{notes_preview}</div>
          <div class="actions">
            <a class="chip" href="xh://notes">{ui_text('action_open_notes_page')}</a>
            <a class="chip" href="xh://settings?action=notes">{ui_text('settings_open_notes')}</a>
          </div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_focus_mode')}</div>
          <div class="value">{self._settings_state_label(bool(self.settings_data.get('focus_mode_enabled', False)))}</div>
          <div class="actions"><a class="chip" href="xh://settings?action=toggle_focus_mode">{ui_text('settings_toggle_focus_mode')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_quick_lock')}</div>
          <div class="value">Ctrl+Alt+L</div>
          <div class="actions"><a class="chip" href="xh://settings?action=quick_lock">{ui_text('settings_lock_now')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_capture')}</div>
          <div class="value">Ctrl+Alt+S</div>
          <div class="actions"><a class="chip" href="xh://settings?action=capture_page">{ui_text('settings_capture_page')}</a></div>
        </div>
        """
        return self._inject_settings_cards(base_html, extra)

    def handle_internal_request(self, view: BrowserView, url: QUrl) -> None:
        query = parse_qs(urlsplit(url.toString()).query)
        if url.host() == "settings":
            action = query.get("action", [""])[0]
            if action == "toggle_ad_block":
                self.toggle_ad_block(refresh_internal=False)
            elif action == "notes":
                self.open_notes_dialog(refresh_internal=False)
            elif action == "toggle_focus_mode":
                self.toggle_focus_mode(refresh_internal=False)
            elif action == "quick_lock":
                self.lock_browser_now()
            elif action == "capture_page":
                self.capture_current_page()
        if url.host() == "notes":
            action = query.get("action", [""])[0]
            if action == "edit":
                self.open_notes_dialog(refresh_internal=False)
            elif action == "clear":
                self.clear_notes(refresh_internal=False)
            view.load_internal("xh://notes", ui_text("notes_title"), self.build_notes_html())
            self.update_tab(view)
            return
        super().handle_internal_request(view, url)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.lock_overlay is not None:
            self.lock_overlay.setGeometry(self.rect())


BrowserWindow = EnhancedBrowserWindow


class MasterPasswordDialog(QDialog):
    def __init__(self, mode: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.mode = mode
        self.setWindowTitle(ui_text("dialog_master_password"))
        self.current_input = QLineEdit()
        self.current_input.setEchoMode(QLineEdit.Password)
        self.new_input = QLineEdit()
        self.new_input.setEchoMode(QLineEdit.Password)
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)

        layout = QVBoxLayout(self)
        if mode == "set":
            layout.addWidget(QLabel(ui_text("master_password_intro")))
        form = QFormLayout()
        if mode in {"unlock", "change"}:
            form.addRow(
                ui_text("master_password_current") if mode == "change" else ui_text("master_password_unlock"),
                self.current_input,
            )
        if mode in {"set", "change"}:
            form.addRow(ui_text("master_password_new"), self.new_input)
            form.addRow(ui_text("master_password_confirm"), self.confirm_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        ok_button = buttons.button(QDialogButtonBox.Ok)
        ok_button.setText(
            ui_text("master_password_unlock")
            if mode == "unlock"
            else (ui_text("master_password_set") if mode == "set" else ui_text("master_password_change"))
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def payload(self) -> dict[str, str]:
        return {
            "current": self.current_input.text(),
            "new": self.new_input.text(),
            "confirm": self.confirm_input.text(),
        }

    def accept(self) -> None:
        payload = self.payload()
        if self.mode in {"unlock", "change"} and not payload["current"]:
            QMessageBox.warning(self, APP_NAME, ui_text("master_password_required"))
            return
        if self.mode in {"set", "change"}:
            if not payload["new"]:
                QMessageBox.warning(self, APP_NAME, ui_text("master_password_required"))
                return
            if payload["new"] != payload["confirm"]:
                QMessageBox.warning(self, APP_NAME, ui_text("master_password_mismatch"))
                return
        super().accept()


class TabSearchDialog(QDialog):
    def __init__(self, tabs_data: list[dict[str, Any]], title: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(880, 460)
        self.tabs_data = tabs_data
        self.filtered_indices: list[int] = []
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(ui_text("field_search"))
        self.search_input.textChanged.connect(self.refresh)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels([ui_text("field_title"), ui_text("field_url"), ui_text("tab_search_workspace")])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.doubleClicked.connect(lambda _index: self.accept())

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(self.search_input)
        layout.addWidget(self.table)
        layout.addWidget(buttons)
        self.refresh()

    def refresh(self) -> None:
        needle = self.search_input.text().strip().lower()
        self.filtered_indices = []
        for index, item in enumerate(self.tabs_data):
            haystack = " ".join(
                [
                    str(item.get("title") or ""),
                    str(item.get("url") or ""),
                    str(item.get("workspace") or ""),
                    str(item.get("kind") or ""),
                ]
            ).lower()
            if needle and needle not in haystack:
                continue
            self.filtered_indices.append(index)
        self.table.setRowCount(len(self.filtered_indices))
        for row, index in enumerate(self.filtered_indices):
            item = self.tabs_data[index]
            self.table.setItem(row, 0, QTableWidgetItem(str(item.get("title") or "")))
            self.table.setItem(row, 1, QTableWidgetItem(str(item.get("url") or "")))
            self.table.setItem(row, 2, QTableWidgetItem(str(item.get("workspace") or "")))

    def selected_index(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return -1
        row = rows[0].row()
        return self.filtered_indices[row] if 0 <= row < len(self.filtered_indices) else -1


class CommandPaletteDialog(QDialog):
    def __init__(self, commands: list[dict[str, Any]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("dialog_command_palette"))
        self.resize(860, 460)
        self.commands = commands
        self.filtered_indices: list[int] = []
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(ui_text("field_search"))
        self.search_input.textChanged.connect(self.refresh)
        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels([ui_text("field_title"), ui_text("field_url")])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.doubleClicked.connect(lambda _index: self.accept())

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(self.search_input)
        layout.addWidget(self.table)
        layout.addWidget(buttons)
        self.refresh()

    def refresh(self) -> None:
        needle = self.search_input.text().strip().lower()
        self.filtered_indices = []
        for index, item in enumerate(self.commands):
            haystack = " ".join([str(item.get("title") or ""), str(item.get("detail") or ""), str(item.get("keywords") or "")]).lower()
            if needle and needle not in haystack:
                continue
            self.filtered_indices.append(index)
        self.table.setRowCount(len(self.filtered_indices))
        for row, index in enumerate(self.filtered_indices):
            item = self.commands[index]
            self.table.setItem(row, 0, QTableWidgetItem(str(item.get("title") or "")))
            self.table.setItem(row, 1, QTableWidgetItem(str(item.get("detail") or "")))

    def selected_index(self) -> int:
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return -1
        row = rows[0].row()
        return self.filtered_indices[row] if 0 <= row < len(self.filtered_indices) else -1


APP_NAME = "XH-CODEX浏览器"
APP_VERSION = "0.6.0"


class ProductBrowserWindow(EnhancedBrowserWindow):
    def __init__(self, private_mode: bool = False) -> None:
        self.private_mode = private_mode
        self.private_profile: QWebEngineProfile | None = None
        self.bookmark_bar: QToolBar | None = None
        self.find_bar: QToolBar | None = None
        self.find_input: QLineEdit | None = None
        self._startup_tasks_done = False
        self._suppress_session_save = True
        self.child_windows: list[ProductBrowserWindow] = []
        self.shortcuts: list[QShortcut] = []
        super().__init__()
        self._apply_window_icon()
        self._ensure_bookmark_bar()
        self._ensure_find_bar()
        self._setup_shortcuts()
        self._suppress_session_save = False
        if self.private_mode:
            self._activate_private_mode()
        QTimer.singleShot(0, self._run_startup_sequence)

    def _apply_window_icon(self) -> None:
        base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
        icon_path = base / "assets" / "xh2_star.ico"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

    def _build_secondary_profile(self) -> QWebEngineProfile:
        profile = QWebEngineProfile(self)
        profile.downloadRequested.connect(self.handle_download_requested)
        profile_settings = profile.settings()
        profile_settings.setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
        profile_settings.setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        profile_settings.setAttribute(QWebEngineSettings.FullScreenSupportEnabled, True)
        return profile

    def _activate_private_mode(self) -> None:
        self.private_profile = self._build_secondary_profile()
        self._suppress_session_save = True
        while self.tabs.count():
            widget = self.tabs.widget(0)
            self.tabs.removeTab(0)
            if widget:
                widget.deleteLater()
        self.add_tab(QUrl(self.settings_data["homepage"]), private=True)
        self._suppress_session_save = False
        self.statusBar().showMessage(ui_text("message_private_tab_hint"), 3000)

    def _run_startup_sequence(self) -> None:
        if self._startup_tasks_done:
            return
        self._startup_tasks_done = True
        if not self.private_mode and self.settings_data.get("startup_locked", True):
            if not self._ensure_master_password():
                self.close()
                return
        if not self.private_mode and self.settings_data.get("session_restore_enabled", True):
            self.restore_last_session(silent=True)

    def _ensure_master_password(self) -> bool:
        blob = str(self.settings_data.get("master_password_blob") or "")
        if not blob:
            dialog = MasterPasswordDialog("set", self)
            if not dialog.exec():
                return False
            payload = dialog.payload()
            self.settings_data["master_password_blob"] = build_master_password_blob(payload["new"])
            self.store.save_settings(self.settings_data)
            self.statusBar().showMessage(ui_text("status_master_password_set"), 2500)
            return True
        for _attempt in range(3):
            dialog = MasterPasswordDialog("unlock", self)
            if not dialog.exec():
                return False
            payload = dialog.payload()
            if verify_master_password_blob(blob, payload["current"]):
                return True
            QMessageBox.warning(self, APP_NAME, ui_text("master_password_incorrect"))
        return False

    def change_master_password(self) -> None:
        dialog = MasterPasswordDialog("change", self)
        if not dialog.exec():
            return
        payload = dialog.payload()
        blob = str(self.settings_data.get("master_password_blob") or "")
        if blob and not verify_master_password_blob(blob, payload["current"]):
            QMessageBox.warning(self, APP_NAME, ui_text("master_password_incorrect"))
            return
        self.settings_data["master_password_blob"] = build_master_password_blob(payload["new"])
        self.store.save_settings(self.settings_data)
        QMessageBox.information(self, APP_NAME, ui_text("message_master_password_changed"))
        self.statusBar().showMessage(ui_text("status_master_password_changed"), 2500)

    def _setup_shortcuts(self) -> None:
        for shortcut in self.shortcuts:
            shortcut.setParent(None)
        self.shortcuts = []
        bindings = [
            ("Ctrl+K", self.open_command_palette),
            ("Ctrl+Shift+P", self.new_private_tab),
            ("Ctrl+F", self.open_find_bar),
            ("Ctrl+Shift+T", self.restore_last_closed_tab),
            ("Ctrl+Shift+B", self.toggle_bookmark_bar),
            ("Ctrl+P", self.open_tab_search),
        ]
        for sequence, handler in bindings:
            shortcut = QShortcut(QKeySequence(sequence), self)
            shortcut.activated.connect(handler)
            self.shortcuts.append(shortcut)

    def _ensure_bookmark_bar(self) -> None:
        if self.bookmark_bar is not None:
            return
        self.addToolBarBreak()
        self.bookmark_bar = QToolBar("Bookmarks", self)
        self.bookmark_bar.setMovable(False)
        self.addToolBar(self.bookmark_bar)
        self.refresh_bookmark_bar()

    def _ensure_find_bar(self) -> None:
        if self.find_bar is not None:
            return
        self.find_bar = QToolBar("Find", self)
        self.find_bar.setMovable(False)
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText(ui_text("action_find_in_page"))
        self.find_input.textChanged.connect(self._find_text_changed)
        prev_button = QPushButton(ui_text("action_previous"))
        next_button = QPushButton(ui_text("action_next"))
        close_button = QPushButton(ui_text("action_close_find"))
        prev_button.clicked.connect(lambda: self.find_in_page(backward=True))
        next_button.clicked.connect(lambda: self.find_in_page(backward=False))
        close_button.clicked.connect(self.close_find_bar)
        self.find_bar.addWidget(self.find_input)
        self.find_bar.addWidget(prev_button)
        self.find_bar.addWidget(next_button)
        self.find_bar.addWidget(close_button)
        self.addToolBar(Qt.BottomToolBarArea, self.find_bar)
        self.find_bar.hide()

    def _build_app_menu(self) -> None:
        super()._build_app_menu()
        privacy_menu = self.menuBar().addMenu(ui_text("menu_privacy"))
        privacy_menu.addAction(ui_text("action_private_tab"), self.new_private_tab)
        privacy_menu.addAction(ui_text("action_change_master_password"), self.change_master_password)

        tools_menu = self.menuBar().addMenu(ui_text("menu_tools"))
        tools_menu.addAction(ui_text("action_command_palette"), self.open_command_palette)
        tools_menu.addAction(ui_text("action_tab_search"), self.open_tab_search)
        tools_menu.addAction(ui_text("action_find_in_page"), self.open_find_bar)
        tools_menu.addAction(ui_text("action_restore_session"), self.restore_last_session)

        window_menu = self.menuBar().addMenu(ui_text("menu_window"))
        toggle_label = (
            ui_text("action_hide_bookmark_bar")
            if self.settings_data.get("bookmark_bar_visible", True)
            else ui_text("action_show_bookmark_bar")
        )
        window_menu.addAction(toggle_label, self.toggle_bookmark_bar)

    def _build_nav_toolbar(self) -> None:
        super()._build_nav_toolbar()
        if self.nav_bar is not None:
            self.nav_bar.addSeparator()
            for text, handler in (
                (ui_text("action_private_tab"), self.new_private_tab),
                (ui_text("action_tab_search"), self.open_tab_search),
                (ui_text("action_command_palette"), self.open_command_palette),
            ):
                action = QAction(text, self)
                action.triggered.connect(handler)
                self.nav_bar.addAction(action)

    def _apply_theme(self) -> None:
        theme = THEMES.get(str(self.settings_data.get("theme", "sky")), THEMES["sky"])
        dark_mode = self.settings_data.get("theme") == "graphite"
        field_background = "#1b2230" if dark_mode else "#ffffff"
        panel_background = "#232c3a" if dark_mode else "rgba(255,255,255,0.88)"
        self.setStyleSheet(
            f"""
            QMainWindow, QDialog {{
                background: {theme['window']};
                color: {theme['text']};
                font-family: "Segoe UI", "Microsoft YaHei UI";
            }}
            QMenuBar {{
                background: transparent;
                color: {theme['text']};
                padding: 6px 10px;
            }}
            QMenu {{
                background: {panel_background};
                color: {theme['text']};
                border: 1px solid {theme['toolbar_border']};
                border-radius: 10px;
                padding: 6px;
            }}
            QMenuBar::item {{
                padding: 8px 12px;
                border-radius: 10px;
            }}
            QMenuBar::item:selected, QMenu::item:selected {{
                background: {theme['menu_hover']};
            }}
            QToolBar {{
                background: {panel_background};
                border: 1px solid {theme['toolbar_border']};
                border-radius: 16px;
                spacing: 8px;
                padding: 8px;
                margin: 8px 12px 0 12px;
            }}
            QLineEdit, QTextEdit, QTableWidget, QComboBox {{
                background: {field_background};
                color: {theme['text']};
                border: 1px solid {theme['field_border']};
                border-radius: 12px;
                padding: 8px 10px;
                selection-background-color: {theme['button']};
            }}
            QPushButton {{
                background: {theme['button']};
                border: 0;
                border-radius: 12px;
                color: {theme['button_text']};
                padding: 9px 14px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background: {theme['button_hover']};
            }}
            QStatusBar {{
                background: transparent;
                color: {theme['text']};
                padding: 4px 12px 10px 12px;
            }}
            QProgressBar {{
                border: 1px solid {theme['field_border']};
                border-radius: 10px;
                background: {field_background};
                color: {theme['text']};
                text-align: center;
            }}
            QProgressBar::chunk {{
                background: {theme['button']};
                border-radius: 8px;
            }}
            QTabWidget::pane {{
                border: none;
                margin: 8px 12px 12px 12px;
            }}
            QTabBar::tab {{
                background: {theme['tab']};
                color: {theme['text']};
                border: 1px solid {theme['tab_border']};
                padding: 10px 16px;
                margin-right: 4px;
                border-top-left-radius: 14px;
                border-top-right-radius: 14px;
            }}
            QTabBar::tab:selected {{
                background: {theme['tab_selected']};
                font-weight: 700;
            }}
            """
        )
        self.statusBar().showMessage(ui_text("status_ui_refreshed"), 1500)

    def add_tab(self, url: QUrl | None = None, private: bool = False) -> BrowserView:
        profile = self.private_profile if private and self.private_profile is not None else self.profile
        view = BrowserView(profile, self)
        view.private_mode = private
        index = self.tabs.addTab(view, ui_text("private_tab_title") if private else ui_text("tab_new"))
        self.tabs.setCurrentIndex(index)
        self._apply_zoom_to_view(view)
        view.urlChanged.connect(lambda qurl, current=view: self.on_url_changed(current, qurl))
        view.titleChanged.connect(lambda _title, current=view: self.update_tab(current))
        view.loadFinished.connect(lambda ok, current=view: self.on_load_finished(current, ok))
        view.iconChanged.connect(lambda _icon, current=view: self.update_tab(current))
        view.internal_navigation_requested.connect(lambda internal, current=view: self.handle_internal_request(current, internal))
        target = url or QUrl(self.settings_data["homepage"])
        if target.scheme() == "xh":
            self.handle_internal_request(view, target)
        else:
            view.load_external(target)
        self.save_session_state()
        return view

    def update_tab(self, view: BrowserView) -> None:
        super().update_tab(view)
        index = self.tabs.indexOf(view)
        if index < 0:
            return
        title = view.display_title()[:24] or ui_text("tab_new")
        if getattr(view, "private_mode", False):
            title = f"[{ui_text('private_badge')}] {title}"
        self.tabs.setTabText(index, title)

    def new_private_tab(self) -> None:
        if self.private_profile is None:
            self.private_profile = self._build_secondary_profile()
        self.add_tab(QUrl(self.settings_data["homepage"]), private=True)
        self.statusBar().showMessage(ui_text("status_private_tab_opened"), 2000)

    def remember_closed_tab(self, view: BrowserView) -> None:
        if getattr(view, "private_mode", False) or self.private_mode:
            return
        super().remember_closed_tab(view)

    def record_history(self, view: BrowserView) -> None:
        if getattr(view, "private_mode", False) or self.private_mode:
            return
        super().record_history(view)

    def on_url_changed(self, view: BrowserView, qurl: QUrl) -> None:
        super().on_url_changed(view, qurl)
        self.save_session_state()

    def on_current_tab_changed(self, index: int) -> None:
        super().on_current_tab_changed(index)
        self.save_session_state()

    def close_tab(self, index: int) -> None:
        super().close_tab(index)
        self.save_session_state()

    def save_session_state(self) -> None:
        if self._suppress_session_save or self.private_mode or not self.settings_data.get("session_restore_enabled", True):
            return
        session_tabs: list[dict[str, Any]] = []
        current_real_index = 0
        visible_counter = 0
        current_widget = self.current_view()
        for index in range(self.tabs.count()):
            widget = self.tabs.widget(index)
            if not isinstance(widget, BrowserView) or getattr(widget, "private_mode", False):
                continue
            session_tabs.append(
                {
                    "url": widget.display_url() or self.settings_data["homepage"],
                    "title": widget.display_title(),
                    "workspace": "Main",
                    "private": False,
                }
            )
            if widget is current_widget:
                current_real_index = visible_counter
            visible_counter += 1
        self.settings_data["saved_session"] = session_tabs
        self.settings_data["saved_session_index"] = current_real_index
        self.store.save_settings(self.settings_data)

    def restore_last_session(self, silent: bool = False) -> None:
        session_tabs = self.settings_data.get("saved_session", [])
        if self.private_mode or not session_tabs:
            if not silent:
                QMessageBox.information(self, APP_NAME, ui_text("message_session_empty"))
            return
        self._suppress_session_save = True
        while self.tabs.count():
            widget = self.tabs.widget(0)
            self.tabs.removeTab(0)
            if widget:
                widget.deleteLater()
        for item in session_tabs:
            self.add_tab(QUrl(str(item.get("url") or self.settings_data["homepage"])))
        target_index = min(int(self.settings_data.get("saved_session_index", 0)), max(0, self.tabs.count() - 1))
        if self.tabs.count():
            self.tabs.setCurrentIndex(target_index)
        self._suppress_session_save = False
        self.save_session_state()
        if not silent:
            self.statusBar().showMessage(ui_text("status_session_restored"), 2500)

    def refresh_bookmark_bar(self) -> None:
        if self.bookmark_bar is None:
            return
        self.bookmark_bar.clear()
        self.bookmark_bar.setVisible(bool(self.settings_data.get("bookmark_bar_visible", True)))
        if not self.settings_data.get("bookmark_bar_visible", True):
            return
        for bookmark in self.bookmarks[:12]:
            action = QAction(bookmark.get("title", ""), self)
            action.triggered.connect(lambda checked=False, url=bookmark.get("url", ""): self.load_address(url))
            self.bookmark_bar.addAction(action)
        if self.bookmarks:
            self.bookmark_bar.addSeparator()
        manage_action = QAction(ui_text("dialog_manage_bookmarks"), self)
        manage_action.triggered.connect(self.manage_bookmarks)
        self.bookmark_bar.addAction(manage_action)

    def toggle_bookmark_bar(self) -> None:
        current = bool(self.settings_data.get("bookmark_bar_visible", True))
        self.settings_data["bookmark_bar_visible"] = not current
        self.store.save_settings(self.settings_data)
        self.refresh_bookmark_bar()
        self.menuBar().clear()
        self._build_app_menu()
        self.statusBar().showMessage(
            ui_text("status_bookmark_bar_hidden" if current else "status_bookmark_bar_shown"),
            2000,
        )

    def open_find_bar(self) -> None:
        if self.find_bar is None or self.find_input is None:
            QMessageBox.information(self, APP_NAME, ui_text("message_no_find_target"))
            return
        self.find_bar.show()
        self.find_input.setFocus()
        self.statusBar().showMessage(ui_text("status_find_started"), 1500)

    def close_find_bar(self) -> None:
        if self.find_bar is not None:
            self.find_bar.hide()
        if self.find_input is not None:
            self.find_input.clear()
        if view := self.current_view():
            view.findText("")
        self.statusBar().showMessage(ui_text("status_find_closed"), 1500)

    def _find_text_changed(self, _text: str) -> None:
        self.find_in_page(backward=False)

    def find_in_page(self, backward: bool = False) -> None:
        if self.find_input is None:
            return
        view = self.current_view()
        if not view:
            QMessageBox.information(self, APP_NAME, ui_text("message_no_find_target"))
            return
        flags = QWebEnginePage.FindBackward if backward else QWebEnginePage.FindFlags()
        view.findText(self.find_input.text(), flags)

    def open_tab_search(self) -> None:
        tabs_data = []
        for index in range(self.tabs.count()):
            widget = self.tabs.widget(index)
            if not isinstance(widget, BrowserView):
                continue
            tabs_data.append(
                {
                    "index": index,
                    "title": widget.display_title(),
                    "url": widget.display_url(),
                    "workspace": ui_text("private_badge") if getattr(widget, "private_mode", False) else "Main",
                }
            )
        dialog = TabSearchDialog(tabs_data, ui_text("dialog_tab_search"), self)
        if dialog.exec():
            selected = dialog.selected_index()
            if selected >= 0:
                self.tabs.setCurrentIndex(int(tabs_data[selected]["index"]))

    def open_command_palette(self) -> None:
        commands: list[dict[str, Any]] = [
            {"title": ui_text("command_open_settings"), "detail": "xh://settings", "action": lambda: self.open_settings_page()},
            {"title": ui_text("command_open_go"), "detail": "xh://go", "action": lambda: self.load_address("xh://go")},
            {"title": ui_text("command_open_gomoku"), "detail": "xh://gomoku", "action": lambda: self.load_address("xh://gomoku")},
            {"title": ui_text("command_new_tab"), "detail": ui_text("new_tab"), "action": self.new_tab},
            {"title": ui_text("command_private_tab"), "detail": ui_text("action_private_tab"), "action": self.new_private_tab},
            {"title": ui_text("command_find_in_page"), "detail": ui_text("action_find_in_page"), "action": self.open_find_bar},
            {"title": ui_text("command_tab_search"), "detail": ui_text("action_tab_search"), "action": self.open_tab_search},
            {"title": ui_text("command_restore_session"), "detail": ui_text("action_restore_session"), "action": self.restore_last_session},
            {"title": ui_text("command_toggle_bookmark_bar"), "detail": ui_text("settings_bookmark_bar"), "action": self.toggle_bookmark_bar},
        ]
        for theme_code in THEMES:
            commands.append(
                {
                    "title": f"{ui_text('command_change_theme')} · {theme_label(theme_code)}",
                    "detail": theme_code,
                    "action": lambda code=theme_code: self.change_theme(code),
                }
            )
        for bookmark in self.bookmarks[:20]:
            commands.append(
                {
                    "title": bookmark.get("title", ""),
                    "detail": bookmark.get("url", ""),
                    "keywords": ui_text("command_open_url"),
                    "action": lambda url=bookmark.get("url", ""): self.load_address(url),
                }
            )
        dialog = CommandPaletteDialog(commands, self)
        if dialog.exec():
            selected = dialog.selected_index()
            if selected >= 0:
                commands[selected]["action"]()

    def add_current_bookmark(self) -> None:
        super().add_current_bookmark()
        self.refresh_bookmark_bar()

    def manage_bookmarks(self) -> None:
        super().manage_bookmarks()
        self.refresh_bookmark_bar()

    def build_settings_html(self) -> str:
        base_html = super().build_settings_html()
        extra = f"""
        <div class="card">
          <div class="label">{ui_text('settings_master_password')}</div>
          <div class="value">{ui_text('settings_set_master_password')}</div>
          <div class="actions"><a class="chip" href="xh://settings?action=change_master_password">{ui_text('action_change_master_password')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_privacy')}</div>
          <div class="value">{ui_text('message_private_tab_hint')}</div>
          <div class="actions"><a class="chip" href="xh://settings?action=private_tab">{ui_text('action_private_tab')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_bookmark_bar')}</div>
          <div class="value">{'ON' if self.settings_data.get('bookmark_bar_visible', True) else 'OFF'}</div>
          <div class="actions"><a class="chip" href="xh://settings?action=toggle_bookmark_bar">{ui_text('settings_toggle_bookmark_bar')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_command_palette')}</div>
          <div class="value">Ctrl+K</div>
          <div class="actions"><a class="chip" href="xh://settings?action=command_palette">{ui_text('settings_open_command_palette')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_session_restore')}</div>
          <div class="value">{'ON' if self.settings_data.get('session_restore_enabled', True) else 'OFF'}</div>
          <div class="actions"><a class="chip" href="xh://settings?action=restore_session">{ui_text('action_restore_session')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('dialog_tab_search')}</div>
          <div class="value">Ctrl+P</div>
          <div class="actions"><a class="chip" href="xh://settings?action=tab_search">{ui_text('settings_open_tab_search')}</a></div>
        </div>
        """
        return base_html.replace("</div>\n          </div>\n        </body>", f"{extra}</div>\n          </div>\n        </body>")

    def handle_internal_request(self, view: BrowserView, url: QUrl) -> None:
        query = parse_qs(urlsplit(url.toString()).query)
        if url.host() == "settings":
            action = query.get("action", [""])[0]
            if action == "change_master_password":
                self.change_master_password()
            elif action == "private_tab":
                self.new_private_tab()
            elif action == "toggle_bookmark_bar":
                self.toggle_bookmark_bar()
            elif action == "command_palette":
                self.open_command_palette()
            elif action == "tab_search":
                self.open_tab_search()
            elif action == "restore_session":
                self.restore_last_session()
            elif action == "find":
                self.open_find_bar()
        super().handle_internal_request(view, url)

    def closeEvent(self, event: QCloseEvent) -> None:
        self.save_session_state()
        super().closeEvent(event)


PRODUCT_PLUS_TRANSLATIONS = {
    "zh-CN": {
        "menu_xh_plus": "XH+",
        "action_open_notes": "本地便签",
        "action_open_notes_page": "打开便签页",
        "action_quick_lock": "快速锁定",
        "action_unlock_now": "立即解锁",
        "action_focus_mode": "开启专注模式",
        "action_exit_focus_mode": "退出专注模式",
        "action_capture_page": "页面截图",
        "action_enable_ad_block": "开启广告与跟踪拦截",
        "action_disable_ad_block": "关闭广告与跟踪拦截",
        "settings_ad_block": "广告与跟踪拦截",
        "settings_notes": "本地便签",
        "settings_focus_mode": "专注模式",
        "settings_capture": "页面截图",
        "settings_quick_lock": "快速锁定",
        "settings_open_notes": "打开或编辑便签",
        "settings_toggle_focus_mode": "切换专注模式",
        "settings_capture_page": "保存当前页截图",
        "settings_lock_now": "立即锁定浏览器",
        "settings_blocked_requests": "已拦截请求",
        "notes_title": "本地便签",
        "notes_empty": "还没有写下任何内容。",
        "notes_hint": "这里适合记录临时网址、待办、账号提示或你想稍后再看的内容。",
        "notes_edit": "编辑便签",
        "notes_clear": "清空便签",
        "notes_saved": "便签已保存",
        "status_notes_saved": "便签已保存",
        "status_notes_cleared": "便签已清空",
        "status_focus_mode_on": "已进入专注模式",
        "status_focus_mode_off": "已退出专注模式",
        "status_browser_locked": "浏览器已锁定",
        "status_browser_unlocked": "浏览器已解锁",
        "status_page_captured": "页面截图已保存：{name}",
        "status_ad_block_on": "广告与跟踪拦截已开启",
        "status_ad_block_off": "广告与跟踪拦截已关闭",
        "status_tracker_blocked": "已拦截可疑请求：{count}",
        "message_capture_failed": "当前页面截图保存失败。",
        "message_lock_requires_password": "需要先设置主密码，才能使用快速锁定。",
        "message_browser_locked": "浏览器已锁定，请输入主密码解锁。",
        "message_note_locked": "便签是纯本地内容，不会上传到网络。",
        "lock_title": "XH-CODEX 已锁定",
        "lock_subtitle": "输入主密码即可继续浏览。",
        "lock_hint": "锁定期间不会记录新的操作。你也可以最小化窗口，稍后回来解锁。",
        "value_enabled": "开启",
        "value_disabled": "关闭",
        "command_open_notes": "打开本地便签",
        "command_toggle_focus_mode": "切换专注模式",
        "command_quick_lock": "快速锁定浏览器",
        "command_capture_page": "保存当前页截图",
        "command_toggle_ad_block": "切换广告与跟踪拦截",
        "address_internal_notes": "本地便签 :: xh://notes",
    },
    "en-US": {
        "menu_xh_plus": "XH+",
        "action_open_notes": "Local Notes",
        "action_open_notes_page": "Open Notes Page",
        "action_quick_lock": "Quick Lock",
        "action_unlock_now": "Unlock Now",
        "action_focus_mode": "Enable Focus Mode",
        "action_exit_focus_mode": "Exit Focus Mode",
        "action_capture_page": "Capture Page",
        "action_enable_ad_block": "Enable Ad/Tracker Blocking",
        "action_disable_ad_block": "Disable Ad/Tracker Blocking",
        "settings_ad_block": "Ad & Tracker Blocking",
        "settings_notes": "Local Notes",
        "settings_focus_mode": "Focus Mode",
        "settings_capture": "Page Capture",
        "settings_quick_lock": "Quick Lock",
        "settings_open_notes": "Open or Edit Notes",
        "settings_toggle_focus_mode": "Toggle Focus Mode",
        "settings_capture_page": "Save Current Page Screenshot",
        "settings_lock_now": "Lock the Browser Now",
        "settings_blocked_requests": "Blocked Requests",
        "notes_title": "Local Notes",
        "notes_empty": "You have not written anything here yet.",
        "notes_hint": "Use this space for quick URLs, todos, account hints, or pages you want to revisit later.",
        "notes_edit": "Edit Notes",
        "notes_clear": "Clear Notes",
        "notes_saved": "Notes saved",
        "status_notes_saved": "Notes saved",
        "status_notes_cleared": "Notes cleared",
        "status_focus_mode_on": "Focus mode enabled",
        "status_focus_mode_off": "Focus mode closed",
        "status_browser_locked": "Browser locked",
        "status_browser_unlocked": "Browser unlocked",
        "status_page_captured": "Page screenshot saved: {name}",
        "status_ad_block_on": "Ad & tracker blocking enabled",
        "status_ad_block_off": "Ad & tracker blocking disabled",
        "status_tracker_blocked": "Suspicious requests blocked: {count}",
        "message_capture_failed": "Failed to save a screenshot for the current page.",
        "message_lock_requires_password": "Set a master password before using quick lock.",
        "message_browser_locked": "Browser locked. Enter the master password to continue.",
        "message_note_locked": "Notes stay local and are never uploaded anywhere.",
        "lock_title": "XH-CODEX Locked",
        "lock_subtitle": "Enter the master password to continue browsing.",
        "lock_hint": "No new actions are recorded while locked. You can minimize the window and unlock later.",
        "value_enabled": "Enabled",
        "value_disabled": "Disabled",
        "command_open_notes": "Open local notes",
        "command_toggle_focus_mode": "Toggle focus mode",
        "command_quick_lock": "Quick lock the browser",
        "command_capture_page": "Save a screenshot of the current page",
        "command_toggle_ad_block": "Toggle ad & tracker blocking",
        "address_internal_notes": "Local Notes :: xh://notes",
    },
}
for language_code, additions in PRODUCT_PLUS_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(language_code, {}).update(additions)
TRANSLATIONS["en-GB"].update(PRODUCT_PLUS_TRANSLATIONS["en-US"])
for language_code in ("fr-FR", "ru-RU"):
    TRANSLATIONS.setdefault(language_code, {}).update(PRODUCT_PLUS_TRANSLATIONS["en-US"])

DEFAULT_SETTINGS.update(
    {
        "ad_block_enabled": True,
        "focus_mode_enabled": False,
        "notes_text": "",
    }
)
APP_VERSION = "0.7.0"

BLOCKED_TRACKER_SUFFIXES = {
    "doubleclick.net",
    "googlesyndication.com",
    "google-analytics.com",
    "googletagmanager.com",
    "googletagservices.com",
    "googleadservices.com",
    "scorecardresearch.com",
    "outbrain.com",
    "taboola.com",
    "hotjar.com",
    "criteo.com",
    "criteo.net",
    "amazon-adsystem.com",
    "ads-twitter.com",
    "analytics.twitter.com",
    "app-measurement.com",
}
BLOCKED_TRACKER_HOSTS = {
    "connect.facebook.net",
    "hm.baidu.com",
}


class TrackerBlocker(QWebEngineUrlRequestInterceptor):
    blocked = Signal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.enabled = True

    def interceptRequest(self, info) -> None:
        if not self.enabled:
            return
        url = info.requestUrl()
        if url.scheme() not in {"http", "https"}:
            return
        host = url.host().lower()
        if not host:
            return
        if host in BLOCKED_TRACKER_HOSTS or any(host == suffix or host.endswith(f".{suffix}") for suffix in BLOCKED_TRACKER_SUFFIXES):
            info.block(True)
            self.blocked.emit(host)


class NotesDialog(QDialog):
    def __init__(self, note_text: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(ui_text("notes_title"))
        self.resize(720, 520)
        self.editor = QTextEdit()
        self.editor.setPlaceholderText(ui_text("notes_hint"))
        self.editor.setPlainText(note_text)

        tip = QLabel(ui_text("message_note_locked"))
        tip.setWordWrap(True)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(tip)
        layout.addWidget(self.editor)
        layout.addWidget(buttons)

    def note_text(self) -> str:
        return self.editor.toPlainText().rstrip()


class CodexBrowserWindow(ProductBrowserWindow):
    def __init__(self, private_mode: bool = False) -> None:
        self.profile_blockers: dict[int, TrackerBlocker] = {}
        self.blocked_request_count = 0
        self.blocked_request_hosts: list[str] = []
        self.lock_overlay: QWidget | None = None
        self.lock_status_label: QLabel | None = None
        self.lock_hint_label: QLabel | None = None
        self.unlock_button: QPushButton | None = None
        super().__init__(private_mode=private_mode)
        self._ensure_profile_blocker(self.profile)
        if self.private_profile is not None:
            self._ensure_profile_blocker(self.private_profile)
        self._apply_focus_mode_ui(show_message=False)

    def _build_secondary_profile(self) -> QWebEngineProfile:
        profile = super()._build_secondary_profile()
        self._ensure_profile_blocker(profile)
        return profile

    def _ensure_profile_blocker(self, profile: QWebEngineProfile) -> None:
        key = id(profile)
        blocker = self.profile_blockers.get(key)
        if blocker is None:
            blocker = TrackerBlocker(self)
            blocker.blocked.connect(self._record_blocked_request)
            self.profile_blockers[key] = blocker
            profile.setUrlRequestInterceptor(blocker)
        blocker.enabled = bool(self.settings_data.get("ad_block_enabled", True))

    def _record_blocked_request(self, host: str) -> None:
        self.blocked_request_count += 1
        if host:
            self.blocked_request_hosts = [host] + [item for item in self.blocked_request_hosts if item != host]
            self.blocked_request_hosts = self.blocked_request_hosts[:8]
        if self.blocked_request_count in {1, 5} or self.blocked_request_count % 10 == 0:
            self.statusBar().showMessage(ui_text("status_tracker_blocked", count=self.blocked_request_count), 1400)

    def _settings_state_label(self, enabled: bool) -> str:
        return ui_text("value_enabled" if enabled else "value_disabled")

    def _inject_settings_cards(self, base_html: str, extra_html: str) -> str:
        marker = "</div>\n          </div>\n        </body>"
        if marker in base_html:
            return base_html.replace(marker, f"{extra_html}</div>\n          </div>\n        </body>")
        return base_html.replace("</body>", f"{extra_html}</body>")

    def _ensure_lock_overlay(self) -> None:
        if self.lock_overlay is not None:
            self.lock_overlay.setGeometry(self.rect())
            return
        overlay = QWidget(self)
        overlay.setGeometry(self.rect())
        overlay.setStyleSheet("background: rgba(8, 18, 31, 0.88);")
        layout = QVBoxLayout(overlay)
        layout.setContentsMargins(36, 36, 36, 36)
        layout.addStretch()

        card = QWidget(overlay)
        card.setStyleSheet(
            """
            QWidget {
                background: rgba(255, 255, 255, 0.95);
                border: 1px solid rgba(126, 188, 243, 0.42);
                border-radius: 24px;
            }
            QLabel {
                color: #16324d;
            }
            """
        )
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 26, 28, 26)

        title = QLabel(ui_text("lock_title"))
        title.setStyleSheet("font-size: 28px; font-weight: 800;")
        subtitle = QLabel(ui_text("lock_subtitle"))
        subtitle.setWordWrap(True)
        self.lock_hint_label = QLabel(ui_text("lock_hint"))
        self.lock_hint_label.setWordWrap(True)
        self.lock_status_label = QLabel(ui_text("message_browser_locked"))
        self.lock_status_label.setWordWrap(True)
        self.lock_status_label.setStyleSheet("color: #497197;")
        self.unlock_button = QPushButton(ui_text("action_unlock_now"))
        self.unlock_button.clicked.connect(self.prompt_unlock)

        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addWidget(self.lock_hint_label)
        card_layout.addWidget(self.lock_status_label)
        card_layout.addSpacing(8)
        card_layout.addWidget(self.unlock_button)

        layout.addWidget(card, alignment=Qt.AlignCenter)
        layout.addStretch()
        overlay.hide()

        self.lock_overlay = overlay

    def _ensure_master_password_configured(self) -> bool:
        blob = str(self.settings_data.get("master_password_blob") or "")
        if blob:
            return True
        dialog = MasterPasswordDialog("set", self)
        if not dialog.exec():
            return False
        payload = dialog.payload()
        self.settings_data["master_password_blob"] = build_master_password_blob(payload["new"])
        self.store.save_settings(self.settings_data)
        self.statusBar().showMessage(ui_text("status_master_password_set"), 2500)
        return True

    def lock_browser_now(self) -> None:
        if self.private_mode:
            return
        if not self._ensure_master_password_configured():
            QMessageBox.information(self, APP_NAME, ui_text("message_lock_requires_password"))
            return
        self._ensure_lock_overlay()
        if self.lock_overlay is not None:
            self.lock_overlay.setGeometry(self.rect())
            self.lock_overlay.show()
            self.lock_overlay.raise_()
        self.statusBar().showMessage(ui_text("status_browser_locked"), 1800)

    def prompt_unlock(self) -> None:
        blob = str(self.settings_data.get("master_password_blob") or "")
        if not blob:
            if self.lock_overlay is not None:
                self.lock_overlay.hide()
            return
        dialog = MasterPasswordDialog("unlock", self)
        if not dialog.exec():
            return
        payload = dialog.payload()
        if not verify_master_password_blob(blob, payload["current"]):
            QMessageBox.warning(self, APP_NAME, ui_text("master_password_incorrect"))
            return
        if self.lock_overlay is not None:
            self.lock_overlay.hide()
        self.statusBar().showMessage(ui_text("status_browser_unlocked"), 1800)

    def _apply_focus_mode_ui(self, show_message: bool = True) -> None:
        enabled = bool(self.settings_data.get("focus_mode_enabled", False))
        if self.nav_bar is not None:
            self.nav_bar.setVisible(not enabled)
        if self.bookmark_bar is not None:
            self.bookmark_bar.setVisible(not enabled and bool(self.settings_data.get("bookmark_bar_visible", True)))
        if self.find_bar is not None and enabled:
            self.find_bar.hide()
        self.menuBar().setVisible(not enabled)
        self.statusBar().setVisible(not enabled)
        self.tabs.tabBar().setVisible(not enabled)
        if show_message:
            self.statusBar().showMessage(ui_text("status_focus_mode_on" if enabled else "status_focus_mode_off"), 1800)

    def toggle_focus_mode(self, refresh_internal: bool = True) -> None:
        self.settings_data["focus_mode_enabled"] = not bool(self.settings_data.get("focus_mode_enabled", False))
        self.store.save_settings(self.settings_data)
        self._apply_focus_mode_ui()
        self.menuBar().clear()
        self._build_app_menu()
        if refresh_internal:
            self.refresh_current_internal_page()

    def toggle_ad_block(self, refresh_internal: bool = True) -> None:
        enabled = not bool(self.settings_data.get("ad_block_enabled", True))
        self.settings_data["ad_block_enabled"] = enabled
        self.store.save_settings(self.settings_data)
        for blocker in self.profile_blockers.values():
            blocker.enabled = enabled
        self.statusBar().showMessage(ui_text("status_ad_block_on" if enabled else "status_ad_block_off"), 2000)
        self.menuBar().clear()
        self._build_app_menu()
        if refresh_internal:
            self.refresh_current_internal_page()

    def open_notes_dialog(self, refresh_internal: bool = True) -> None:
        dialog = NotesDialog(str(self.settings_data.get("notes_text") or ""), self)
        if not dialog.exec():
            return
        self.settings_data["notes_text"] = dialog.note_text()
        self.store.save_settings(self.settings_data)
        self.statusBar().showMessage(ui_text("status_notes_saved"), 2000)
        if refresh_internal:
            self.refresh_current_internal_page()

    def clear_notes(self, refresh_internal: bool = True) -> None:
        self.settings_data["notes_text"] = ""
        self.store.save_settings(self.settings_data)
        self.statusBar().showMessage(ui_text("status_notes_cleared"), 2000)
        if refresh_internal:
            self.refresh_current_internal_page()

    def capture_current_page(self) -> None:
        view = self.current_view()
        if not view:
            return
        target_dir = self.default_download_directory()
        target_dir.mkdir(parents=True, exist_ok=True)
        file_name = f"xh-capture-{datetime.now().strftime('%Y%m%d-%H%M%S')}.png"
        target_path = target_dir / file_name
        if view.grab().save(str(target_path), "PNG"):
            self.statusBar().showMessage(ui_text("status_page_captured", name=file_name), 2600)
            return
        QMessageBox.warning(self, APP_NAME, ui_text("message_capture_failed"))

    def build_notes_html(self) -> str:
        theme = THEMES.get(str(self.settings_data.get("theme", "sky")), THEMES["sky"])
        note_text = str(self.settings_data.get("notes_text") or "").strip()
        rendered_note = html.escape(note_text).replace("\n", "<br>") if note_text else f"<span style='color:#6f8da8;'>{ui_text('notes_empty')}</span>"
        recent_hosts = "".join(f"<li>{html.escape(host)}</li>" for host in self.blocked_request_hosts[:5]) or "<li>None</li>"
        return f"""
        <!doctype html>
        <html lang="zh-CN">
        <head>
          <meta charset="utf-8">
          <title>{ui_text('notes_title')}</title>
          <style>
            body {{
              margin: 0;
              font-family: "Segoe UI", "Microsoft YaHei UI", sans-serif;
              background: {theme['window']};
              color: {theme['text']};
            }}
            .wrap {{ max-width: 980px; margin: 0 auto; padding: 44px 24px 64px; }}
            .hero {{ display: flex; justify-content: space-between; gap: 16px; align-items: flex-start; flex-wrap: wrap; }}
            .title {{ font-size: 42px; margin: 0 0 8px; }}
            .sub {{ color: #577b9f; line-height: 1.7; max-width: 700px; }}
            .grid {{ display: grid; grid-template-columns: 1.4fr .8fr; gap: 18px; margin-top: 28px; }}
            .card {{ background: rgba(255,255,255,.86); border: 1px solid rgba(126,188,243,.35); border-radius: 20px; padding: 22px; box-shadow: 0 18px 34px rgba(34, 98, 158, 0.11); }}
            .label {{ font-size: 12px; letter-spacing: .12em; text-transform: uppercase; color: #5a88af; margin-bottom: 10px; }}
            .actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 18px; }}
            .button {{ display: inline-block; text-decoration: none; background: {theme['button']}; color: {theme['button_text']}; padding: 10px 14px; border-radius: 12px; font-weight: 700; }}
            .note {{ min-height: 260px; white-space: normal; line-height: 1.9; font-size: 16px; word-break: break-word; }}
            ul {{ margin: 0; padding-left: 20px; line-height: 1.8; }}
          </style>
        </head>
        <body>
          <div class="wrap">
            <div class="hero">
              <div>
                <h1 class="title">{ui_text('notes_title')}</h1>
                <div class="sub">{ui_text('notes_hint')}</div>
              </div>
              <div class="actions">
                <a class="button" href="xh://notes?action=edit">{ui_text('notes_edit')}</a>
                <a class="button" href="xh://notes?action=clear">{ui_text('notes_clear')}</a>
                <a class="button" href="xh://settings">{ui_text('settings')}</a>
              </div>
            </div>
            <div class="grid">
              <div class="card">
                <div class="label">{ui_text('notes_saved')}</div>
                <div class="note">{rendered_note}</div>
              </div>
              <div class="card">
                <div class="label">{ui_text('settings_ad_block')}</div>
                <div><strong>{self._settings_state_label(bool(self.settings_data.get('ad_block_enabled', True)))}</strong></div>
                <div style="margin-top:12px;">{ui_text('settings_blocked_requests')}: <strong>{self.blocked_request_count}</strong></div>
                <ul style="margin-top:12px;">{recent_hosts}</ul>
              </div>
            </div>
          </div>
        </body>
        </html>
        """

    def build_go_html(self) -> str:
        releases = [
            ("0.1.0", "基础网页访问、标签页和轻量界面"),
            ("0.2.0", "收藏、密码库、xh://settings"),
            ("0.3.0", "下载管理、历史记录、可打包运行"),
            ("0.4.0", "语言切换、xh://go、xh://gomoku、离线错误页"),
            ("0.5.0", "历史搜索、恢复标签、书签分组、密码导入导出、网址联想、主题/缩放/阅读模式"),
            ("0.6.0", "隐私标签、主密码、命令面板、标签搜索、会话恢复、书签栏"),
            ("0.7.0", "广告拦截、快速锁定、本地便签、专注模式、页面截图"),
        ]
        release_items = "".join(f"<li><strong>{version}</strong> · {html.escape(note)}</li>" for version, note in releases)
        theme = THEMES.get(str(self.settings_data.get("theme", "sky")), THEMES["sky"])
        return f"""
        <!doctype html>
        <html lang="zh-CN">
        <head>
          <meta charset="utf-8">
          <title>{APP_NAME}</title>
          <style>
            body {{
              margin: 0;
              font-family: "Segoe UI", "Microsoft YaHei UI", sans-serif;
              background:
                radial-gradient(circle at top left, rgba(126,188,243,.34), transparent 30%),
                radial-gradient(circle at bottom right, rgba(88,150,214,.20), transparent 32%),
                {theme['window']};
              color: {theme['text']};
            }}
            .wrap {{ max-width: 1080px; margin: 0 auto; padding: 52px 24px 70px; }}
            h1 {{ font-size: 58px; margin: 0 0 12px; letter-spacing: -.03em; }}
            .sub {{ font-size: 19px; line-height: 1.75; color: #3f698e; max-width: 820px; }}
            .actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 24px; }}
            .button {{ display: inline-block; text-decoration: none; background: {theme['button']}; color: {theme['button_text']}; padding: 11px 16px; border-radius: 14px; font-weight: 700; }}
            .grid {{ display: grid; grid-template-columns: 1.2fr 1fr; gap: 18px; margin-top: 28px; }}
            .card {{ background: rgba(255,255,255,.86); border: 1px solid rgba(126,188,243,.35); border-radius: 22px; padding: 22px; box-shadow: 0 18px 34px rgba(34, 98, 158, 0.11); }}
            .label {{ font-size: 12px; letter-spacing: .12em; text-transform: uppercase; color: #5a88af; margin-bottom: 10px; }}
            ul {{ margin: 0; padding-left: 20px; line-height: 1.85; }}
          </style>
        </head>
        <body>
          <div class="wrap">
            <h1>{ui_text('go_title')}</h1>
            <div class="sub">{ui_text('go_subtitle')}</div>
            <div class="actions">
              <a class="button" href="xh://settings">{ui_text('settings')}</a>
              <a class="button" href="xh://gomoku">{ui_text('gomoku_title')}</a>
              <a class="button" href="xh://notes">{ui_text('notes_title')}</a>
              <a class="button" href="{html.escape(self.settings_data['homepage'])}">{ui_text('home')}</a>
            </div>
            <div class="grid">
              <div class="card">
                <div class="label">XH-CODEX</div>
                <div>{ui_text('go_features')}</div>
                <ul style="margin-top:14px;">
                  <li>内置主密码与快速锁定，适合共用电脑时临时离开。</li>
                  <li>提供本地便签页 `xh://notes`，适合记网址、待办和临时账号提示。</li>
                  <li>轻量广告与跟踪拦截默认开启，重点减少常见跟踪请求。</li>
                  <li>支持专注模式与页面截图，更适合阅读和整理资料。</li>
                </ul>
              </div>
              <div class="card">
                <div class="label">{ui_text('go_release_title')}</div>
                <ul>{release_items}</ul>
                <div style="margin-top:12px;"><strong>Current:</strong> {APP_VERSION}</div>
              </div>
            </div>
          </div>
        </body>
        </html>
        """

    def _build_app_menu(self) -> None:
        super()._build_app_menu()
        extra_menu = self.menuBar().addMenu(ui_text("menu_xh_plus"))
        extra_menu.addAction(ui_text("action_open_notes"), lambda: self.load_address("xh://notes"))
        extra_menu.addAction(ui_text("action_quick_lock"), self.lock_browser_now)
        focus_label = ui_text("action_exit_focus_mode") if self.settings_data.get("focus_mode_enabled", False) else ui_text("action_focus_mode")
        extra_menu.addAction(focus_label, self.toggle_focus_mode)
        block_label = ui_text("action_disable_ad_block") if self.settings_data.get("ad_block_enabled", True) else ui_text("action_enable_ad_block")
        extra_menu.addAction(block_label, self.toggle_ad_block)
        extra_menu.addAction(ui_text("action_capture_page"), self.capture_current_page)

    def _build_nav_toolbar(self) -> None:
        super()._build_nav_toolbar()
        if self.nav_bar is None:
            return
        self.nav_bar.addSeparator()
        for text, handler in (
            (ui_text("action_open_notes"), lambda: self.load_address("xh://notes")),
            (ui_text("action_quick_lock"), self.lock_browser_now),
            (ui_text("action_capture_page"), self.capture_current_page),
        ):
            action = QAction(text, self)
            action.triggered.connect(handler)
            self.nav_bar.addAction(action)

    def _setup_shortcuts(self) -> None:
        super()._setup_shortcuts()
        bindings = [
            ("Ctrl+Alt+L", self.lock_browser_now),
            ("Ctrl+Alt+N", lambda: self.load_address("xh://notes")),
            ("Ctrl+Alt+F", self.toggle_focus_mode),
            ("Ctrl+Alt+S", self.capture_current_page),
            ("Ctrl+Alt+A", self.toggle_ad_block),
        ]
        for sequence, handler in bindings:
            shortcut = QShortcut(QKeySequence(sequence), self)
            shortcut.activated.connect(handler)
            self.shortcuts.append(shortcut)

    def open_command_palette(self) -> None:
        commands: list[dict[str, Any]] = [
            {"title": ui_text("command_open_settings"), "detail": "xh://settings", "action": lambda: self.open_settings_page()},
            {"title": ui_text("command_open_go"), "detail": "xh://go", "action": lambda: self.load_address("xh://go")},
            {"title": ui_text("command_open_gomoku"), "detail": "xh://gomoku", "action": lambda: self.load_address("xh://gomoku")},
            {"title": ui_text("command_open_notes"), "detail": "xh://notes", "action": lambda: self.load_address("xh://notes")},
            {"title": ui_text("command_new_tab"), "detail": ui_text("new_tab"), "action": self.new_tab},
            {"title": ui_text("command_private_tab"), "detail": ui_text("action_private_tab"), "action": self.new_private_tab},
            {"title": ui_text("command_find_in_page"), "detail": ui_text("action_find_in_page"), "action": self.open_find_bar},
            {"title": ui_text("command_tab_search"), "detail": ui_text("action_tab_search"), "action": self.open_tab_search},
            {"title": ui_text("command_restore_session"), "detail": ui_text("action_restore_session"), "action": self.restore_last_session},
            {"title": ui_text("command_toggle_bookmark_bar"), "detail": ui_text("settings_bookmark_bar"), "action": self.toggle_bookmark_bar},
            {"title": ui_text("command_toggle_focus_mode"), "detail": "Ctrl+Alt+F", "action": self.toggle_focus_mode},
            {"title": ui_text("command_quick_lock"), "detail": "Ctrl+Alt+L", "action": self.lock_browser_now},
            {"title": ui_text("command_capture_page"), "detail": "Ctrl+Alt+S", "action": self.capture_current_page},
            {"title": ui_text("command_toggle_ad_block"), "detail": "Ctrl+Alt+A", "action": self.toggle_ad_block},
        ]
        for theme_code in THEMES:
            commands.append(
                {
                    "title": f"{ui_text('command_change_theme')} · {theme_label(theme_code)}",
                    "detail": theme_code,
                    "action": lambda code=theme_code: self.change_theme(code),
                }
            )
        for bookmark in self.bookmarks[:20]:
            commands.append(
                {
                    "title": bookmark.get("title", ""),
                    "detail": bookmark.get("url", ""),
                    "keywords": ui_text("command_open_url"),
                    "action": lambda url=bookmark.get("url", ""): self.load_address(url),
                }
            )
        dialog = CommandPaletteDialog(commands, self)
        if dialog.exec():
            selected = dialog.selected_index()
            if selected >= 0:
                commands[selected]["action"]()

    def build_settings_html(self) -> str:
        base_html = super().build_settings_html()
        notes_text = str(self.settings_data.get("notes_text") or "").strip()
        notes_preview = html.escape(notes_text[:72]).replace("\n", " / ") if notes_text else ui_text("notes_empty")
        extra = f"""
        <div class="card">
          <div class="label">{ui_text('settings_ad_block')}</div>
          <div class="value">{self._settings_state_label(bool(self.settings_data.get('ad_block_enabled', True)))}</div>
          <div style="margin-top:12px;">{ui_text('settings_blocked_requests')}: <strong>{self.blocked_request_count}</strong></div>
          <div class="actions"><a class="chip" href="xh://settings?action=toggle_ad_block">{ui_text('action_disable_ad_block') if self.settings_data.get('ad_block_enabled', True) else ui_text('action_enable_ad_block')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_notes')}</div>
          <div class="value">{notes_preview}</div>
          <div class="actions">
            <a class="chip" href="xh://notes">{ui_text('action_open_notes_page')}</a>
            <a class="chip" href="xh://settings?action=notes">{ui_text('settings_open_notes')}</a>
          </div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_focus_mode')}</div>
          <div class="value">{self._settings_state_label(bool(self.settings_data.get('focus_mode_enabled', False)))}</div>
          <div class="actions"><a class="chip" href="xh://settings?action=toggle_focus_mode">{ui_text('settings_toggle_focus_mode')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_quick_lock')}</div>
          <div class="value">Ctrl+Alt+L</div>
          <div class="actions"><a class="chip" href="xh://settings?action=quick_lock">{ui_text('settings_lock_now')}</a></div>
        </div>
        <div class="card">
          <div class="label">{ui_text('settings_capture')}</div>
          <div class="value">Ctrl+Alt+S</div>
          <div class="actions"><a class="chip" href="xh://settings?action=capture_page">{ui_text('settings_capture_page')}</a></div>
        </div>
        """
        return self._inject_settings_cards(base_html, extra)

    def handle_internal_request(self, view: BrowserView, url: QUrl) -> None:
        query = parse_qs(urlsplit(url.toString()).query)
        if url.host() == "settings":
            action = query.get("action", [""])[0]
            if action == "toggle_ad_block":
                self.toggle_ad_block(refresh_internal=False)
            elif action == "notes":
                self.open_notes_dialog(refresh_internal=False)
            elif action == "toggle_focus_mode":
                self.toggle_focus_mode(refresh_internal=False)
            elif action == "quick_lock":
                self.lock_browser_now()
            elif action == "capture_page":
                self.capture_current_page()
        if url.host() == "notes":
            action = query.get("action", [""])[0]
            if action == "edit":
                self.open_notes_dialog(refresh_internal=False)
            elif action == "clear":
                self.clear_notes(refresh_internal=False)
            view.load_internal("xh://notes", ui_text("notes_title"), self.build_notes_html())
            self.update_tab(view)
            return
        super().handle_internal_request(view, url)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.lock_overlay is not None:
            self.lock_overlay.setGeometry(self.rect())


BrowserWindow = CodexBrowserWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName("XH-CODEX")
    app.setProperty("ui_texts", TRANSLATIONS["zh-CN"])
    window = BrowserWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
