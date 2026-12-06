/* ЗАВ·ОПЕРБЛОК — запускатель для Windows.
 * Кладёт встроенный pult.html в %LOCALAPPDATA%\ZavOperblok\app и открывает его отдельным окном-приложением
 * в Microsoft Edge (есть в каждой Windows 10/11), иначе в Chrome / Яндекс Браузере, иначе — браузером по умолчанию.
 * Отдельный профиль браузера (%LOCALAPPDATA%\ZavOperblok\profile) хранит статистику и настройки.
 * Сборка: см. build.sh (mingw-w64). Сетевых запросов не делает. */
#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#include <windows.h>
#include <shellapi.h>
#include <shlobj.h>
#include <stdio.h>
#include <wchar.h>
#include "pult_html.h" /* unsigned char pult_html[]; unsigned int pult_html_len; */

static void msg(const wchar_t *t) { MessageBoxW(NULL, t, L"ЗАВ·ОПЕРБЛОК", MB_OK | MB_ICONWARNING); }

static int exists(const wchar_t *p) { DWORD a = GetFileAttributesW(p); return a != INVALID_FILE_ATTRIBUTES && !(a & FILE_ATTRIBUTE_DIRECTORY); }

static int find_browser(wchar_t *out, size_t n) {
    const wchar_t *envs[] = {L"ProgramFiles(x86)", L"ProgramFiles", L"LOCALAPPDATA"};
    const wchar_t *rel[] = {
        L"\\Microsoft\\Edge\\Application\\msedge.exe",
        L"\\Google\\Chrome\\Application\\chrome.exe",
        L"\\Yandex\\YandexBrowser\\Application\\browser.exe",
    };
    for (int r = 0; r < 3; r++)
        for (int e = 0; e < 3; e++) {
            wchar_t base[MAX_PATH];
            if (!GetEnvironmentVariableW(envs[e], base, MAX_PATH)) continue;
            swprintf(out, n, L"%ls%ls", base, rel[r]);
            if (exists(out)) return 1;
        }
    return 0;
}

/* путь → file:///C:/.../pult.html с %-кодированием (кириллица в имени пользователя, пробелы) */
static void to_url(const wchar_t *path, wchar_t *url, size_t n) {
    char u8[4 * MAX_PATH];
    WideCharToMultiByte(CP_UTF8, 0, path, -1, u8, sizeof u8, NULL, NULL);
    size_t k = swprintf(url, n, L"file:///");
    for (unsigned char *c = (unsigned char *)u8; *c && k + 4 < n; c++) {
        if (*c == '\\') url[k++] = L'/';
        else if ((*c >= 'a' && *c <= 'z') || (*c >= 'A' && *c <= 'Z') || (*c >= '0' && *c <= '9') || strchr("-_.~/:", *c)) url[k++] = *c;
        else k += swprintf(url + k, n - k, L"%%%02X", *c);
    }
    url[k] = 0;
}

int WINAPI wWinMain(HINSTANCE h, HINSTANCE p, PWSTR cmd, int show) {
    (void)h; (void)p; (void)cmd; (void)show;
    wchar_t lad[MAX_PATH], root[MAX_PATH], app[MAX_PATH], prof[MAX_PATH], html[MAX_PATH];
    if (!GetEnvironmentVariableW(L"LOCALAPPDATA", lad, MAX_PATH)) { msg(L"Не найдена папка LOCALAPPDATA."); return 1; }
    swprintf(root, MAX_PATH, L"%ls\\ZavOperblok", lad);
    swprintf(app, MAX_PATH, L"%ls\\app", root);
    swprintf(prof, MAX_PATH, L"%ls\\profile", root);
    swprintf(html, MAX_PATH, L"%ls\\pult.html", app);
    SHCreateDirectoryExW(NULL, app, NULL);
    SHCreateDirectoryExW(NULL, prof, NULL);

    /* всегда записываем свежую версию страницы (данные пациентов там не хранятся) */
    HANDLE f = CreateFileW(html, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) { msg(L"Не удалось записать файл программы в папку пользователя."); return 1; }
    DWORD w = 0; WriteFile(f, pult_html, pult_html_len, &w, NULL); CloseHandle(f);
    if (w != pult_html_len) { msg(L"Не удалось записать файл программы полностью."); return 1; }

    wchar_t url[4 * MAX_PATH * 3], br[MAX_PATH], args[8 * MAX_PATH * 3];
    to_url(html, url, sizeof url / sizeof *url);
    if (find_browser(br, MAX_PATH)) {
        swprintf(args, sizeof args / sizeof *args,
                 L"--app=\"%ls\" --user-data-dir=\"%ls\" --no-first-run --no-default-browser-check --window-size=1500,950 --disable-features=Translate",
                 url, prof);
        if ((INT_PTR)ShellExecuteW(NULL, L"open", br, args, NULL, SW_SHOWMAXIMIZED) > 32) return 0;
    }
    if ((INT_PTR)ShellExecuteW(NULL, L"open", html, NULL, NULL, SW_SHOWNORMAL) > 32) return 0;
    msg(L"Не найден браузер Edge, Chrome или Яндекс. Установите один из них.");
    return 1;
}
